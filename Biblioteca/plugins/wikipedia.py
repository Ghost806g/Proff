from __future__ import annotations

from typing import TYPE_CHECKING, Optional
from urllib.parse import quote

import httpx

from Biblioteca.armazenamento import ArmazenamentoBiblioteca
from Biblioteca.base import DocumentoBiblioteca, FontePlugin, StatusPlugin

if TYPE_CHECKING:
    from Materias.carregador import Materia


class PluginWikipedia(FontePlugin):
    """Consulta a Wikipédia em Português via API oficial e cacheia localmente."""

    id = "wikipedia"
    nome = "Wikipédia (PT-BR)"
    offline_capaz = False

    API_URL = "https://pt.wikipedia.org/w/api.php"
    HEADERS = {
        "User-Agent": "ProjetoProfessor/0.1 (Local Educational Tutor; pt-BR)",
        "Accept": "application/json",
    }

    def __init__(self, armazenamento: ArmazenamentoBiblioteca) -> None:
        self.armazenamento = armazenamento

    async def status(self) -> StatusPlugin:
        contagens = self.armazenamento.contar_por_fonte()
        total = contagens.get(self.id, 0)
        return StatusPlugin(
            id=self.id,
            nome=self.nome,
            ativo=True,
            disponivel=True,
            offline_capaz=False,
            total_documentos=total,
            detalhes=f"API Wikimedia PT-BR ({total} artigo(s) em cache local).",
        )

    async def _buscar_resumo_pagina(
        self,
        client: httpx.AsyncClient,
        titulo: str,
        materia_id: Optional[str],
    ) -> Optional[DocumentoBiblioteca]:
        params = {
            "action": "query",
            "prop": "extracts",
            "exintro": "1",
            "explaintext": "1",
            "exchars": "3500",
            "redirects": "1",
            "titles": titulo,
            "format": "json",
            "utf8": "1",
        }
        resp = await client.get(self.API_URL, params=params)
        if resp.status_code != 200:
            return None
        pages = resp.json().get("query", {}).get("pages", {})
        for page_id, page in pages.items():
            if str(page_id) == "-1" or not page.get("extract"):
                continue
            titulo_final = str(page.get("title") or titulo)
            texto = str(page["extract"]).strip()
            resumo = texto[:280].rsplit(" ", 1)[0] if len(texto) > 280 else texto
            url = f"https://pt.wikipedia.org/wiki/{quote(titulo_final.replace(' ', '_'))}"
            doc = DocumentoBiblioteca(
                id=f"wikipedia:{titulo_final}",
                titulo=f"{titulo_final} (Wikipédia)",
                conteudo=texto,
                resumo=resumo,
                fonte=self.id,
                url=url,
                confianca=0.90,
                materia_id=materia_id,
                metadados={"pageid": page_id},
            )
            self.armazenamento.upsert_documento(doc)
            return doc
        return None

    async def buscar(
        self,
        query: str,
        materia_id: Optional[str] = None,
        limite: int = 3,
        materia: Optional["Materia"] = None,
    ) -> list[DocumentoBiblioteca]:
        """Pesquisa na Wikipédia em PT-BR; retorna cache local caso offline."""
        docs: list[DocumentoBiblioteca] = []
        try:
            async with httpx.AsyncClient(
                timeout=3.5, headers=self.HEADERS, follow_redirects=True
            ) as client:
                resp = await client.get(
                    self.API_URL,
                    params={
                        "action": "query",
                        "list": "search",
                        "srsearch": query,
                        "srlimit": str(limite),
                        "utf8": "1",
                        "format": "json",
                    },
                )
                if resp.status_code == 200:
                    itens = resp.json().get("query", {}).get("search", [])
                    for item in itens[:limite]:
                        titulo = item.get("title")
                        if not titulo:
                            continue
                        doc = await self._buscar_resumo_pagina(client, titulo, materia_id)
                        if doc:
                            docs.append(doc)
        except Exception:
            pass

        if docs:
            return docs[:limite]

        cache = self.armazenamento.buscar_hibrido(
            query=query,
            materia_id=materia_id,
            fontes=[self.id],
            limite=limite,
        )
        return [r.documento for r in cache]

    async def sincronizar(self, materia: "Materia") -> int:
        """Pré-baixa todos os tópicos de Wikipédia definidos na matéria."""
        indexados = 0
        try:
            async with httpx.AsyncClient(
                timeout=5.0, headers=self.HEADERS, follow_redirects=True
            ) as client:
                for topico in materia.fontes_biblioteca.wikipedia_topicos:
                    doc = await self._buscar_resumo_pagina(client, topico, materia.id)
                    if doc:
                        indexados += 1
        except Exception:
            pass
        return indexados

