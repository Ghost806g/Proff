from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, Any, Optional

from pydantic import BaseModel, Field

if TYPE_CHECKING:
    from Materias.carregador import Materia


class DocumentoBiblioteca(BaseModel):
    """Unidade de conhecimento indexada ou retornada por um plugin da Biblioteca."""

    id: str
    titulo: str
    conteudo: str
    resumo: str = ""
    fonte: str
    url: str = ""
    confianca: float = 0.85
    materia_id: Optional[str] = None
    metadados: dict[str, Any] = Field(default_factory=dict)


class ResultadoBusca(BaseModel):
    """Resultado ranqueado de uma consulta à Biblioteca."""

    documento: DocumentoBiblioteca
    score: float
    trecho: str = ""


class StatusPlugin(BaseModel):
    """Estado operacional e estatísticas de um plugin da Biblioteca."""

    id: str
    nome: str
    ativo: bool = True
    disponivel: bool = False
    offline_capaz: bool = False
    total_documentos: int = 0
    detalhes: str = ""


class FontePlugin(ABC):
    """Contrato base para todos os plugins de conhecimento da Biblioteca."""

    id: str
    nome: str
    offline_capaz: bool = False

    @abstractmethod
    async def status(self) -> StatusPlugin:
        """Retorna disponibilidade atual e contagem de documentos do plugin."""

    @abstractmethod
    async def buscar(
        self,
        query: str,
        materia_id: Optional[str] = None,
        limite: int = 4,
        materia: Optional["Materia"] = None,
    ) -> list[DocumentoBiblioteca]:
        """Executa busca textual ou via API na fonte representada pelo plugin."""

    async def sincronizar(self, materia: "Materia") -> int:
        """Pré-carrega materiais da disciplina no cache local. Retorna qtd indexada."""
        return 0

