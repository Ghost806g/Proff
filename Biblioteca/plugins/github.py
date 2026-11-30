from __future__ import annotations

from typing import TYPE_CHECKING, Optional

import httpx

from Biblioteca.armazenamento import ArmazenamentoBiblioteca
from Biblioteca.base import DocumentoBiblioteca, FontePlugin, StatusPlugin

if TYPE_CHECKING:
    from Materias.carregador import Materia


class PluginGitHub(FontePlugin):
    """Consulta repositórios curados no GitHub e cacheia READMEs e guias Markdown."""

    id = "github"
    nome = "GitHub (Repositórios Curados)"
    offline_capaz = False

    API_BASE = "https://api.github.com"

    def __init__(
        self,
        armazenamento: ArmazenamentoBiblioteca,
        token: str = "",
    ) -> None:
        self.armazenamento = armazenamento
        self.token = token.strip()

    def _headers(self, raw: bool = False) -> dict[str, str]:
        headers = {
            "User-Agent": "ProjetoProfessor/0.1",
            "Accept": (
                "application/vnd.github.raw+json"
                if raw
                else "application/vnd.github+json"
            ),
        }
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        return headers

    async def status(self) -> StatusPlugin:
        contagens = self.armazenamento.contar_por_fonte()
        total = contagens.get(self.id, 0)
        modo_auth = "com token configurado" if self.token else "sem token (rate-limit público)"
        return StatusPlugin(
            id=self.id,
            nome=self.nome,
            ativo=True,
            disponivel=True,
            offline_capaz=False,
            total_documentos=total,
            detalhes=f"Repositórios curados por matéria, {modo_auth} ({total} em cache).",
        )

    async def _baixar_readme(
        self,
        client: httpx.AsyncClient,
        repo: str,
        materia_id: Optional[str],
    ) -> Optional[DocumentoBiblioteca]:
        url = f"{self.API_BASE}/repos/{repo}/readme"
        resp = await client.get(url, headers=self._headers(raw=True))
        if resp.status_code in (403, 429) or resp.status_code != 200:
            return None
        texto = resp.text.strip()[:7000]
        if not texto:
            return None
        resumo = texto[:280].rsplit(" ", 1)[0] if len(texto) > 280 else texto
        doc = DocumentoBiblioteca(
            id=f"github:{repo}:README",
            titulo=f"{repo} · README",
            conteudo=texto,
            resumo=resumo,
            fonte=self.id,
            url=f"https://github.com/{repo}",
            confianca=0.90,
            materia_id=materia_id,
            metadados={"repo": repo},
        )
        self.armazenamento.upsert_documento(doc)
        return doc

    async def _baixar_markdowns_raiz(
        self,
        client: httpx.AsyncClient,
        repo: str,
        materia_id: Optional[str],
        max_arquivos: int = 2,
    ) -> list[DocumentoBiblioteca]:
        resp = await client.get(
            f"{self.API_BASE}/repos/{repo}/contents/",
            headers=self._headers(raw=False),
        )
        if resp.status_code != 200 or not isinstance(resp.json(), list):
            return []

        arquivos_ignorados = (
            "readme",
            "code_of_conduct",
            "contributing",
            "backers",
            "agents",
            "security",
            "changelog",
            "license",
            "pull_request_template",
            "issue_template",
        )
        docs: list[DocumentoBiblioteca] = []
        for item in resp.json():
            if len(docs) >= max_arquivos:
                break
            nome = str(item.get("name") or "")
            nome_baixo = nome.lower()
            download_url = item.get("download_url")
            if (
                not download_url
                or not nome_baixo.endswith(".md")
                or any(nome_baixo.startswith(ig) for ig in arquivos_ignorados)
            ):
                continue
            r_arq = await client.get(
                download_url,
                headers={"User-Agent": "ProjetoProfessor/0.1"},
            )
            if r_arq.status_code != 200:
                continue
            texto = r_arq.text.strip()[:7000]
            if not texto:
                continue
            doc = DocumentoBiblioteca(
                id=f"github:{repo}:{nome}",
                titulo=f"{repo} · {nome}",
                conteudo=texto,
                resumo=texto[:260],
                fonte=self.id,
                url=str(item.get("html_url") or f"https://github.com/{repo}"),
                confianca=0.90,
                materia_id=materia_id,
                metadados={"repo": repo, "arquivo": nome},
            )
            self.armazenamento.upsert_documento(doc)
            docs.append(doc)
        return docs

    async def buscar(
        self,
        query: str,
        materia_id: Optional[str] = None,
        limite: int = 3,
        materia: Optional["Materia"] = None,
    ) -> list[DocumentoBiblioteca]:
        """Prioriza cache local do GitHub e complementa consultando repos da matéria."""
        em_cache = self.armazenamento.buscar_hibrido(
            query=query,
            materia_id=materia_id,
            fontes=[self.id],
            limite=limite,
        )
        if em_cache:
            return [r.documento for r in em_cache]

        if not materia or not materia.fontes_biblioteca.github_repos:
            return []

        baixados: list[DocumentoBiblioteca] = []
        try:
            async with httpx.AsyncClient(timeout=3.5, follow_redirects=True) as client:
                for repo in materia.fontes_biblioteca.github_repos[:2]:
                    doc = await self._baixar_readme(client, repo, materia.id)
                    if doc:
                        baixados.append(doc)
        except Exception:
            pass
        return baixados[:limite]

    async def sincronizar(self, materia: "Materia") -> int:
        """Baixa READMEs e guias Markdown principais dos repositórios da matéria."""
        indexados = 0
        try:
            async with httpx.AsyncClient(timeout=6.0, follow_redirects=True) as client:
                for repo in materia.fontes_biblioteca.github_repos:
                    doc = await self._baixar_readme(client, repo, materia.id)
                    if doc:
                        indexados += 1
                    extras = await self._baixar_markdowns_raiz(
                        client, repo, materia.id, max_arquivos=2
                    )
                    indexados += len(extras)
        except Exception:
            pass
        return indexados

