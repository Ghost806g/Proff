from __future__ import annotations

from typing import Any, Literal, Optional

from pydantic import BaseModel, Field

from Cerebro.config import FitaNuvemId, ModoCerebro

EstadoAvatar = Literal[
    "explicando",
    "pensando",
    "escrevendo",
    "celebrando",
    "incentivando",
    "pesquisando",
    "ouvindo",
]

AcaoRapidaPedagogica = Literal[
    "analogia",
    "desenhar_lousa",
    "exemplo_codigo",
    "passar_quiz",
    "resumo_rapido",
]


class QuizLousa(BaseModel):
    """Desafio interativo apresentado na lousa."""

    pergunta: str
    alternativas: list[str] = Field(min_length=2)
    correta_indice: int = 0
    explicacao: str = ""


class LousaConteudo(BaseModel):
    """Conteúdo estruturado exibido na lousa da sala de aula."""

    titulo: str
    subtitulo: str = ""
    markdown: str = ""
    codigo: str = ""
    linguagem_codigo: str = "python"
    diagrama_mermaid: str = ""
    quiz: Optional[QuizLousa] = None


class FonteCitada(BaseModel):
    """Referência real da Biblioteca usada pelo professor na resposta."""

    titulo: str
    fonte: str
    url: str = ""
    trecho: str = ""
    confianca: float = 0.85


class RespostaProfessor(BaseModel):
    """Payload completo de resposta de um turno do professor."""

    fala: str
    expressao: EstadoAvatar = "explicando"
    lousa: LousaConteudo
    fontes: list[FonteCitada] = Field(default_factory=list)
    sugestoes_proximos_passos: list[str] = Field(default_factory=list)
    provedor_usado: str = "biblioteca_offline"
    modelo_usado: str = "fallback"
    tarefa_classificada: str = "leve"
    observacao_sistema: str = ""


class PedidoAula(BaseModel):
    """Requisição enviada pela sala de aula quando o aluno interage."""

    materia_id: str
    modulo_id: Optional[str] = None
    mensagem: str = Field(min_length=1, max_length=4000)
    sessao_id: str = "padrao"
    acao_rapida: Optional[AcaoRapidaPedagogica] = None


class RespostaQuizRequest(BaseModel):
    """Registro de resposta do aluno a um quiz da lousa."""

    materia_id: str
    modulo_id: Optional[str] = None
    sessao_id: str = "padrao"
    acertou: bool


class ConfigUpdateRequest(BaseModel):
    """Atualizações parciais no Toca-Fitas e nas fontes."""

    brain_mode: Optional[ModoCerebro] = None
    ollama_base_url: Optional[str] = None
    ollama_chat_model: Optional[str] = None
    ollama_embed_model: Optional[str] = None
    cloud_tape: Optional[FitaNuvemId] = None
    gemini_api_key: Optional[str] = None
    gemini_model: Optional[str] = None
    openrouter_api_key: Optional[str] = None
    openrouter_model: Optional[str] = None
    openai_api_key: Optional[str] = None
    openai_model: Optional[str] = None
    groq_api_key: Optional[str] = None
    groq_model: Optional[str] = None
    claude_api_key: Optional[str] = None
    claude_model: Optional[str] = None
    kiwix_base_url: Optional[str] = None
    github_token: Optional[str] = None


def esquema_json_plano_resposta() -> dict[str, Any]:
    """Retorna JSON Schema plano (sem $defs/$ref) compatível com Gemini, Ollama e OpenAI."""
    return {
        "type": "object",
        "properties": {
            "fala": {
                "type": "string",
                "description": "Fala conversacional do professor em português brasileiro, clara, empática e didática.",
            },
            "expressao": {
                "type": "string",
                "enum": [
                    "explicando",
                    "pensando",
                    "escrevendo",
                    "celebrando",
                    "incentivando",
                    "pesquisando",
                    "ouvindo",
                ],
                "description": "Expressão do avatar do professor adequada ao momento da aula.",
            },
            "lousa": {
                "type": "object",
                "properties": {
                    "titulo": {"type": "string"},
                    "subtitulo": {"type": "string"},
                    "markdown": {
                        "type": "string",
                        "description": "Conteúdo da lousa em Markdown com tópicos, tabelas e LaTeX ($...$ / $$...$$).",
                    },
                    "codigo": {
                        "type": "string",
                        "description": "Exemplo curto de código bem comentado (ou vazio se não necessário).",
                    },
                    "linguagem_codigo": {"type": "string"},
                    "diagrama_mermaid": {
                        "type": "string",
                        "description": "Diagrama Mermaid válido (flowchart TD/LR ou sequenceDiagram) com rótulos entre aspas.",
                    },
                    "quiz": {
                        "type": "object",
                        "nullable": True,
                        "properties": {
                            "pergunta": {"type": "string"},
                            "alternativas": {
                                "type": "array",
                                "items": {"type": "string"},
                            },
                            "correta_indice": {"type": "integer"},
                            "explicacao": {"type": "string"},
                        },
                        "required": ["pergunta", "alternativas", "correta_indice", "explicacao"],
                    },
                },
                "required": ["titulo", "markdown"],
            },
            "sugestoes_proximos_passos": {
                "type": "array",
                "items": {"type": "string"},
                "description": "Até 3 perguntas ou próximos passos curtos sugeridos ao aluno.",
            },
        },
        "required": ["fala", "expressao", "lousa", "sugestoes_proximos_passos"],
    }

