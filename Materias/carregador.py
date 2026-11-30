from __future__ import annotations

from pathlib import Path
from typing import Any, Optional

import yaml
from pydantic import BaseModel, Field


class FontesMateria(BaseModel):
    """Fontes externas curadas para alimentar os plugins da Biblioteca."""

    github_repos: list[str] = Field(default_factory=list)
    wikipedia_topicos: list[str] = Field(default_factory=list)
    kiwix_keywords: list[str] = Field(default_factory=list)


class QuizInicial(BaseModel):
    """Desafio rápido associado a um módulo curricular."""

    pergunta: str
    alternativas: list[str]
    correta_indice: int
    explicacao: str


class ModuloMateria(BaseModel):
    """Unidade didática de uma matéria."""

    id: str
    ordem: int
    titulo: str
    resumo: str
    objetivos: list[str] = Field(default_factory=list)
    topicos: list[str] = Field(default_factory=list)
    diagrama_padrao: str = ""
    exemplo_codigo: str = ""
    linguagem_codigo: str = "python"
    arquivo_conteudo: str
    quiz_inicial: Optional[QuizInicial] = None


class Materia(BaseModel):
    """Representação completa de uma disciplina carregada de materia.yaml."""

    id: str
    codigo: str
    nome: str
    descricao: str
    icone: str = "book"
    cor: str = "#10b981"
    fontes_biblioteca: FontesMateria = Field(default_factory=FontesMateria)
    modulos: list[ModuloMateria] = Field(default_factory=list)


class CarregadorMaterias:
    """Descobre e carrega currículos de disciplinas a partir da pasta Materias."""

    def __init__(self, base_dir: Optional[Path] = None) -> None:
        self.base_dir = Path(base_dir) if base_dir else Path(__file__).resolve().parent
        self._cache: dict[str, tuple[Materia, Path]] = {}
        self._ultimo_mtime: int = 0
        self.recarregar()

    def _calcular_mtime_atual(self) -> int:
        if not self.base_dir.exists():
            return 0
        mtimes = [
            (p / "materia.yaml").stat().st_mtime_ns
            for p in self.base_dir.iterdir()
            if p.is_dir() and (p / "materia.yaml").exists()
        ]
        return max(mtimes, default=0)

    def _garantir_atualizado(self) -> None:
        atual = self._calcular_mtime_atual()
        if atual != self._ultimo_mtime:
            self.recarregar()

    def recarregar(self) -> None:
        """Varre subpastas com materia.yaml e valida cada currículo."""
        self._cache.clear()
        if not self.base_dir.exists():
            return

        for pasta in sorted(self.base_dir.iterdir()):
            if not pasta.is_dir():
                continue
            arquivo_yaml = pasta / "materia.yaml"
            if not arquivo_yaml.exists():
                continue

            dados = yaml.safe_load(arquivo_yaml.read_text(encoding="utf-8")) or {}
            materia = Materia.model_validate(dados)
            materia.modulos.sort(key=lambda mod: mod.ordem)
            self._cache[materia.id] = (materia, pasta)
        self._ultimo_mtime = self._calcular_mtime_atual()

    def listar_materias(self) -> list[Materia]:
        """Retorna todas as matérias carregadas em ordem determinística."""
        self._garantir_atualizado()
        return [item[0] for item in self._cache.values()]

    def obter_materia(self, materia_id: str) -> Optional[Materia]:
        """Busca uma matéria pelo ID."""
        self._garantir_atualizado()
        entrada = self._cache.get(materia_id)
        return entrada[0] if entrada else None

    def obter_modulo(self, materia_id: str, modulo_id: str) -> Optional[ModuloMateria]:
        """Busca um módulo específico dentro de uma matéria."""
        materia = self.obter_materia(materia_id)
        if not materia:
            return None
        for modulo in materia.modulos:
            if modulo.id == modulo_id:
                return modulo
        return None

    def ler_conteudo_modulo(self, materia_id: str, modulo_id: str) -> str:
        """Lê o texto Markdown completo do módulo informado."""
        entrada = self._cache.get(materia_id)
        if not entrada:
            return ""
        materia, pasta = entrada
        modulo = next((m for m in materia.modulos if m.id == modulo_id), None)
        if not modulo:
            return ""

        caminho = (pasta / modulo.arquivo_conteudo).resolve()
        if not caminho.is_file() or pasta.resolve() not in caminho.parents:
            return ""
        return caminho.read_text(encoding="utf-8")

    def obter_todos_documentos_locais(self) -> list[dict[str, Any]]:
        """Extrai todos os módulos em formato pronto para indexação na Biblioteca."""
        documentos: list[dict[str, Any]] = []
        for materia, pasta in self._cache.values():
            for modulo in materia.modulos:
                caminho = (pasta / modulo.arquivo_conteudo).resolve()
                conteudo = caminho.read_text(encoding="utf-8") if caminho.is_file() else ""
                texto_completo = "\n\n".join(
                    parte
                    for parte in [
                        f"# {materia.nome} — {modulo.titulo}",
                        modulo.resumo,
                        f"Objetivos: {'; '.join(modulo.objetivos)}" if modulo.objetivos else "",
                        conteudo,
                    ]
                    if parte
                )
                documentos.append(
                    {
                        "id": f"local:{materia.id}:{modulo.id}",
                        "titulo": f"{materia.codigo} · {modulo.titulo}",
                        "conteudo": texto_completo,
                        "resumo": modulo.resumo,
                        "fonte": "materias_local",
                        "url": f"local://Materias/{pasta.name}/{modulo.arquivo_conteudo}",
                        "confianca": 1.0,
                        "materia_id": materia.id,
                        "metadados": {
                            "modulo_id": modulo.id,
                            "ordem": modulo.ordem,
                            "topicos": modulo.topicos,
                        },
                    }
                )
        return documentos

