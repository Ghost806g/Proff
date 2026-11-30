from __future__ import annotations

from typing import TYPE_CHECKING, Optional

from Biblioteca.armazenamento import ArmazenamentoBiblioteca
from Biblioteca.base import DocumentoBiblioteca, FontePlugin, StatusPlugin

if TYPE_CHECKING:
    from Materias.carregador import CarregadorMaterias, Materia


class PluginMateriasLocal(FontePlugin):
    """Indexa e pesquisa os conteúdos curriculares locais da pasta Materias."""

    id = "materias_local"
    nome = "Matérias Locais (Currículo)"
    offline_capaz = True

    def __init__(
        self,
        armazenamento: ArmazenamentoBiblioteca,
        carregador: "CarregadorMaterias",
    ) -> None:
        self.armazenamento = armazenamento
        self.carregador = carregador

    def indexar_tudo(self) -> int:
        """Indexa todos os módulos de todas as matérias no SQLite FTS5."""
        self.armazenamento.limpar_fonte(self.id)
        docs = self.carregador.obter_todos_documentos_locais()
        for item in docs:
            doc = DocumentoBiblioteca(**item)
            self.armazenamento.upsert_documento(doc)
        return len(docs)

    async def status(self) -> StatusPlugin:
        contagens = self.armazenamento.contar_por_fonte()
        total = contagens.get(self.id, 0)
        return StatusPlugin(
            id=self.id,
            nome=self.nome,
            ativo=True,
            disponivel=total > 0,
            offline_capaz=True,
            total_documentos=total,
            detalhes=f"{len(self.carregador.listar_materias())} disciplina(s) carregadas da pasta Materias.",
        )

    async def buscar(
        self,
        query: str,
        materia_id: Optional[str] = None,
        limite: int = 4,
        materia: Optional["Materia"] = None,
    ) -> list[DocumentoBiblioteca]:
        resultados = self.armazenamento.buscar_hibrido(
            query=query,
            materia_id=materia_id,
            fontes=[self.id],
            limite=limite,
        )
        return [r.documento for r in resultados]

