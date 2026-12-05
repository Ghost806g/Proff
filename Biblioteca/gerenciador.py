from __future__ import annotations

import asyncio
from pathlib import Path
from typing import TYPE_CHECKING, Awaitable, Callable, Optional

from Biblioteca.armazenamento import ArmazenamentoBiblioteca, _recortar_trecho
from Biblioteca.base import DocumentoBiblioteca, ResultadoBusca, StatusPlugin
from Biblioteca.plugins.github import PluginGitHub
from Biblioteca.plugins.kiwix import PluginKiwix
from Biblioteca.plugins.materias_local import PluginMateriasLocal
from Biblioteca.plugins.microsoft_learn import PluginMicrosoftLearn
from Biblioteca.plugins.rfc_redes import PluginRFCRedes
from Biblioteca.plugins.slides_imagens import PluginSlidesImagens
from Biblioteca.plugins.stackoverflow import PluginStackOverflow
from Biblioteca.plugins.wikibooks_c import PluginWikibooksC
from Biblioteca.plugins.wikipedia import PluginWikipedia

if TYPE_CHECKING:
    from Materias.carregador import CarregadorMaterias, Materia

EmbedderFn = Callable[[str], Awaitable[Optional[list[float]]]]


class GerenciadorBiblioteca:
    """Orquestra os plugins de conhecimento e o índice híbrido local da Biblioteca."""

    def __init__(
        self,
        carregador_materias: "CarregadorMaterias",
        db_path: Optional[Path] = None,
        kiwix_base_url: str = "http://127.0.0.1:8888",
        github_token: str = "",
        pasta_zim: Optional[Path] = None,
    ) -> None:
        self.armazenamento = ArmazenamentoBiblioteca(db_path=db_path)
        self.carregador = carregador_materias

        self.plugin_materias = PluginMateriasLocal(self.armazenamento, self.carregador)
        self.plugin_slides = PluginSlidesImagens(self.armazenamento, self.carregador)
        self.plugin_kiwix = PluginKiwix(
            self.armazenamento, base_url=kiwix_base_url, pasta_zim=pasta_zim
        )
        self.plugin_wikipedia = PluginWikipedia(self.armazenamento)
        self.plugin_github = PluginGitHub(self.armazenamento, token=github_token)
        self.plugin_mslearn = PluginMicrosoftLearn(self.armazenamento)
        self.plugin_rfcs = PluginRFCRedes(self.armazenamento)
        self.plugin_wikibooks = PluginWikibooksC(self.armazenamento)
        self.plugin_stackoverflow = PluginStackOverflow(self.armazenamento)

        self.plugins = [
            self.plugin_materias,
            self.plugin_slides,
            self.plugin_mslearn,
            self.plugin_rfcs,
            self.plugin_wikibooks,
            self.plugin_stackoverflow,
            self.plugin_kiwix,
            self.plugin_wikipedia,
            self.plugin_github,
        ]

    def atualizar_config(self, kiwix_base_url: str, github_token: str) -> None:
        """Atualiza URL do Kiwix e token do GitHub após alterações na UI."""
        self.plugin_kiwix.base_url = kiwix_base_url.rstrip("/")
        self.plugin_github.token = github_token.strip()

    def inicializar(self) -> int:
        """Garante que todos os conteúdos locais de Materias e guias curados estejam indexados."""
        total = self.plugin_materias.indexar_tudo()
        total += self.plugin_mslearn.garantir_guias_curados()
        total += self.plugin_rfcs.garantir_rfcs_curadas()
        total += self.plugin_wikibooks.garantir_guias_curados()
        total += self.plugin_stackoverflow.garantir_guias_curados()
        return total

    async def status_plugins(self) -> list[StatusPlugin]:
        """Coleta o estado de todos os plugins em paralelo."""
        resultados = await asyncio.gather(
            *(plugin.status() for plugin in self.plugins),
            return_exceptions=True,
        )
        lista: list[StatusPlugin] = []
        for plugin, res in zip(self.plugins, resultados):
            if isinstance(res, StatusPlugin):
                lista.append(res)
            else:
                lista.append(
                    StatusPlugin(
                        id=plugin.id,
                        nome=plugin.nome,
                        ativo=True,
                        disponivel=False,
                        offline_capaz=plugin.offline_capaz,
                        detalhes=str(res),
                    )
                )
        return lista

    async def _obter_embedding_seguro(
        self, embedder: Optional[EmbedderFn], texto: str
    ) -> Optional[list[float]]:
        if not embedder:
            return None
        try:
            return await embedder(texto)
        except Exception:
            return None

    async def buscar_contexto(
        self,
        query: str,
        materia: Optional["Materia"] = None,
        limite: int = 5,
        usar_online: bool = True,
        embedder: Optional[EmbedderFn] = None,
    ) -> list[ResultadoBusca]:
        """Executa busca híbrida local e complementa com Kiwix, Wikipédia e GitHub."""
        materia_id = materia.id if materia else None
        query_emb = await self._obter_embedding_seguro(embedder, query)

        locais = self.armazenamento.buscar_hibrido(
            query=query,
            query_embedding=query_emb,
            materia_id=materia_id,
            limite=limite,
        )

        tarefas = [
            self.plugin_kiwix.buscar(query, materia_id=materia_id, limite=2, materia=materia),
            self.plugin_mslearn.buscar(query, materia_id=materia_id, limite=2, materia=materia),
            self.plugin_rfcs.buscar(query, materia_id=materia_id, limite=2, materia=materia),
            self.plugin_wikibooks.buscar(query, materia_id=materia_id, limite=2, materia=materia),
            self.plugin_stackoverflow.buscar(query, materia_id=materia_id, limite=2, materia=materia),
        ]
        if usar_online and len(locais) < limite:
            tarefas.append(
                self.plugin_wikipedia.buscar(
                    query, materia_id=materia_id, limite=2, materia=materia
                )
            )
            tarefas.append(
                self.plugin_github.buscar(
                    query, materia_id=materia_id, limite=2, materia=materia
                )
            )

        respostas_externas = await asyncio.gather(*tarefas, return_exceptions=True)

        extras: list[ResultadoBusca] = []
        for resposta in respostas_externas:
            if isinstance(resposta, list):
                for doc in resposta:
                    extras.append(
                        ResultadoBusca(
                            documento=doc,
                            score=round(0.72 * doc.confianca, 4),
                            trecho=_recortar_trecho(doc.conteudo, query),
                        )
                    )

        # Se houver resultados externos recém-cacheados e query_emb existir, gera embedding em background leve
        combinados = locais + extras
        dedup: dict[str, ResultadoBusca] = {}
        for item in combinados:
            chave = item.documento.url or item.documento.id
            anterior = dedup.get(chave)
            if anterior is None or item.score > anterior.score:
                dedup[chave] = item

        ordenados = sorted(dedup.values(), key=lambda r: r.score, reverse=True)
        return ordenados[:limite]

    async def sincronizar_materia(
        self,
        materia: "Materia",
        embedder: Optional[EmbedderFn] = None,
    ) -> dict[str, int]:
        """Baixa fontes externas da matéria para o cache local e gera embeddings."""
        self.inicializar()
        wiki_n, gh_n, kiwix_n, ms_n, rfc_n, wb_n, so_n = await asyncio.gather(
            self.plugin_wikipedia.sincronizar(materia),
            self.plugin_github.sincronizar(materia),
            self.plugin_kiwix.sincronizar(materia),
            self.plugin_mslearn.sincronizar(materia),
            self.plugin_rfcs.sincronizar(materia),
            self.plugin_wikibooks.sincronizar(materia),
            self.plugin_stackoverflow.sincronizar(materia),
        )

        embeddings_gerados = 0
        if embedder:
            pendentes = self.armazenamento.listar_sem_embedding(
                materia_id=materia.id, limite=25
            )
            for doc in pendentes:
                vetor = await self._obter_embedding_seguro(
                    embedder, f"{doc.titulo}\n{doc.resumo}\n{doc.conteudo[:1500]}"
                )
                if vetor:
                    self.armazenamento.atualizar_embedding(doc.id, vetor)
                    embeddings_gerados += 1

        return {
            "wikipedia": wiki_n,
            "github": gh_n,
            "kiwix": kiwix_n,
            "microsoft_learn": ms_n,
            "ietf_rfcs": rfc_n,
            "wikibooks_c": wb_n,
            "stackoverflow": so_n,
            "embeddings": embeddings_gerados,
        }

