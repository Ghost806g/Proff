from __future__ import annotations

import re
from html.parser import HTMLParser
from pathlib import Path
from typing import TYPE_CHECKING, Any, Optional
from urllib.parse import quote, urljoin

import httpx

from Biblioteca.armazenamento import ArmazenamentoBiblioteca
from Biblioteca.base import DocumentoBiblioteca, FontePlugin, StatusPlugin

if TYPE_CHECKING:
    from Materias.carregador import Materia


_TEXTO_LEIA_ME_KIWIX = """Pasta reservada para arquivos .zim da Wikipédia / Wikibooks offline (Kiwix).

Como ativar a Wikipédia 100% offline no Windows:
1. Baixe um arquivo .zim (ex: wikipedia_pt_all_mini ou wikipedia_pt_computer) em:
   https://library.kiwix.org/
2. Salve o arquivo .zim aqui dentro de Biblioteca/dados/kiwix/
3. Baixe o Kiwix Tools (kiwix-serve.exe) no site oficial da Kiwix e execute:
   kiwix-serve --port=8888 Biblioteca/dados/kiwix/*.zim
4. O plugin Kiwix do ProjetoProfessor detecta o servidor local automaticamente em http://127.0.0.1:8888.
"""


class _ExtratorTextoHTML(HTMLParser):
    """Extrai texto legível de páginas HTML do kiwix-serve sem dependências externas."""

    def __init__(self) -> None:
        super().__init__()
        self._ignorar_profundidade = 0
        self._partes: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, Optional[str]]]) -> None:
        if tag.lower() in {"script", "style", "nav", "header", "footer", "noscript"}:
            self._ignorar_profundidade += 1

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() in {"script", "style", "nav", "header", "footer", "noscript"}:
            self._ignorar_profundidade = max(0, self._ignorar_profundidade - 1)
        elif tag.lower() in {"p", "h1", "h2", "h3", "h4", "li", "br", "tr"}:
            self._partes.append("\n")

    def handle_data(self, data: str) -> None:
        if self._ignorar_profundidade == 0 and data.strip():
            self._partes.append(data.strip())

    def texto(self) -> str:
        bruto = " ".join(self._partes)
        bruto = re.sub(r"[ \t]+", " ", bruto)
        bruto = re.sub(r"\n\s*\n+", "\n\n", bruto)
        return bruto.strip()


class _ExtratorLinksBuscaKiwix(HTMLParser):
    """Captura links de resultados da página /search do kiwix-serve."""

    def __init__(self) -> None:
        super().__init__()
        self.links: list[tuple[str, str]] = []
        self._href_atual: Optional[str] = None
        self._texto_atual: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, Optional[str]]]) -> None:
        if tag.lower() == "a":
            mapa = dict(attrs)
            href = mapa.get("href") or ""
            if href and not href.startswith("#") and "/search" not in href:
                self._href_atual = href
                self._texto_atual = []

    def handle_data(self, data: str) -> None:
        if self._href_atual is not None:
            self._texto_atual.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "a" and self._href_atual is not None:
            titulo = " ".join("".join(self._texto_atual).split()).strip()
            if titulo and not self._href_atual.startswith("http"):
                self.links.append((titulo, self._href_atual))
            self._href_atual = None
            self._texto_atual = []


def limpar_html_para_texto(html: str) -> str:
    """Converte HTML de artigo Kiwix em texto limpo."""
    parser = _ExtratorTextoHTML()
    parser.feed(html)
    return parser.texto()


class PluginKiwix(FontePlugin):
    """Plugin offline para consultar arquivos .zim servidos localmente pelo kiwix-serve."""

    id = "kiwix"
    nome = "Kiwix Offline (.zim)"
    offline_capaz = True

    def __init__(
        self,
        armazenamento: ArmazenamentoBiblioteca,
        base_url: str = "http://127.0.0.1:8888",
        pasta_zim: Optional[Path] = None,
    ) -> None:
        self.armazenamento = armazenamento
        self.base_url = base_url.rstrip("/")
        self.pasta_zim = (
            Path(pasta_zim)
            if pasta_zim
            else Path(__file__).resolve().parent.parent / "dados" / "kiwix"
        )
        self._preparar_pasta_zim()

    def _preparar_pasta_zim(self) -> None:
        self.pasta_zim.mkdir(parents=True, exist_ok=True)
        leia_me = self.pasta_zim / "LEIA_ME.txt"
        if not leia_me.exists():
            leia_me.write_text(_TEXTO_LEIA_ME_KIWIX, encoding="utf-8")

    def listar_arquivos_zim(self) -> list[str]:
        """Lista os arquivos .zim presentes na pasta local."""
        if not self.pasta_zim.exists():
            return []
        return sorted(p.name for p in self.pasta_zim.glob("*.zim"))

    async def verificar_servidor(self) -> bool:
        """Checa rapidamente se o kiwix-serve está respondendo."""
        try:
            async with httpx.AsyncClient(timeout=1.5) as client:
                resp = await client.get(f"{self.base_url}/")
                return resp.status_code < 500
        except Exception:
            return False

    async def status(self) -> StatusPlugin:
        zims = self.listar_arquivos_zim()
        tem_binario = (self.pasta_zim / "kiwix-serve.exe").is_file()
        online = await self.verificar_servidor()
        contagens = self.armazenamento.contar_por_fonte()
        total = contagens.get(self.id, 0)

        if online:
            detalhes = f"kiwix-serve ativo em {self.base_url} ({len(zims)} arquivo(s) .zim na pasta)."
        elif zims and tem_binario:
            detalhes = (
                f"kiwix-serve.exe pronto e {len(zims)} .zim detectado(s); será iniciado com iniciar_beta.ps1."
            )
        elif tem_binario:
            detalhes = (
                f"kiwix-serve.exe instalado em {self.pasta_zim.name}/ — coloque um arquivo .zim na pasta para ativar offline."
            )
        elif zims:
            detalhes = (
                f"{len(zims)} .zim detectado(s), mas kiwix-serve não respondeu em {self.base_url}."
            )
        else:
            detalhes = (
                f"Nenhum .zim em {self.pasta_zim.name}/ e kiwix-serve parado ({self.base_url})."
            )

        return StatusPlugin(
            id=self.id,
            nome=self.nome,
            ativo=True,
            disponivel=online or total > 0,
            offline_capaz=True,
            total_documentos=total,
            detalhes=detalhes,
        )

    async def _buscar_caminhos_kiwix(
        self, client: httpx.AsyncClient, termo: str, limite: int
    ) -> list[tuple[str, str]]:
        """Tenta /suggest (JSON) e faz fallback para /search (HTML)."""
        caminhos: list[tuple[str, str]] = []
        try:
            resp = await client.get(f"{self.base_url}/suggest?term={quote(termo)}")
            if resp.status_code == 200:
                dados: Any = resp.json()
                if isinstance(dados, list):
                    for item in dados:
                        if isinstance(item, dict) and item.get("path"):
                            titulo = str(item.get("label") or item.get("value") or item["path"])
                            caminhos.append((titulo, str(item["path"])))
                        if len(caminhos) >= limite:
                            return caminhos
        except Exception:
            pass

        try:
            resp = await client.get(f"{self.base_url}/search?pattern={quote(termo)}")
            if resp.status_code == 200:
                parser = _ExtratorLinksBuscaKiwix()
                parser.feed(resp.text)
                for titulo, href in parser.links:
                    caminhos.append((titulo, href))
                    if len(caminhos) >= limite:
                        break
        except Exception:
            pass

        return caminhos[:limite]

    async def buscar(
        self,
        query: str,
        materia_id: Optional[str] = None,
        limite: int = 4,
        materia: Optional["Materia"] = None,
    ) -> list[DocumentoBiblioteca]:
        """Consulta o kiwix-serve local e cacheia os artigos lidos no SQLite."""
        encontrados: list[DocumentoBiblioteca] = []
        try:
            async with httpx.AsyncClient(timeout=2.0, follow_redirects=True) as client:
                caminhos = await self._buscar_caminhos_kiwix(client, query, limite)
                for titulo, caminho in caminhos:
                    url_artigo = urljoin(f"{self.base_url}/", caminho.lstrip("/"))
                    resp_artigo = await client.get(url_artigo)
                    if resp_artigo.status_code != 200:
                        continue
                    texto = limpar_html_para_texto(resp_artigo.text)
                    if len(texto) < 40:
                        continue
                    texto_recortado = texto[:6000]
                    resumo = texto_recortado[:280].rsplit(" ", 1)[0]
                    doc = DocumentoBiblioteca(
                        id=f"kiwix:{caminho}",
                        titulo=f"{titulo} (Kiwix)",
                        conteudo=texto_recortado,
                        resumo=resumo,
                        fonte=self.id,
                        url=url_artigo,
                        confianca=0.95,
                        materia_id=materia_id,
                        metadados={"caminho_zim": caminho},
                    )
                    self.armazenamento.upsert_documento(doc)
                    encontrados.append(doc)
        except Exception:
            pass

        if encontrados:
            return encontrados[:limite]

        cache = self.armazenamento.buscar_hibrido(
            query=query,
            materia_id=materia_id,
            fontes=[self.id],
            limite=limite,
        )
        return [r.documento for r in cache]

    async def sincronizar(self, materia: "Materia") -> int:
        total = 0
        for kw in materia.fontes_biblioteca.kiwix_keywords[:5]:
            docs = await self.buscar(kw, materia_id=materia.id, limite=1, materia=materia)
            total += len(docs)
        return total

