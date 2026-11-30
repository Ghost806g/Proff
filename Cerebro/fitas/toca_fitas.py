from __future__ import annotations

from typing import Any

from Cerebro.config import ConfigSistema
from Cerebro.fitas.base import FitaIA
from Cerebro.fitas.claude import FitaClaude
from Cerebro.fitas.gemini import FitaGemini
from Cerebro.fitas.ollama import FitaOllama
from Cerebro.fitas.openai_compat import FitaOpenAICompat


class TocaFitas:
    """Gerencia a Fita Local (Ollama) e o catálogo intercambiável de Fitas Nuvem."""

    def __init__(self, config: ConfigSistema) -> None:
        self.config = config
        self.fita_local: FitaOllama
        self.fitas_nuvem: dict[str, FitaIA] = {}
        self.recarregar(config)

    def recarregar(self, config: ConfigSistema) -> None:
        """Reconstrói os adaptadores das fitas a partir da configuração atual."""
        self.config = config
        self.fita_local = FitaOllama(
            base_url=config.ollama_base_url,
            chat_model=config.ollama_chat_model,
            embed_model=config.ollama_embed_model,
        )
        self.fitas_nuvem = {
            "gemini": FitaGemini(
                api_key=config.gemini_api_key,
                model=config.gemini_model,
            ),
            "openrouter": FitaOpenAICompat(
                tape_id="openrouter",
                nome="OpenRouter",
                base_url="https://openrouter.ai/api/v1",
                api_key=config.openrouter_api_key,
                model=config.openrouter_model,
                extra_headers={
                    "HTTP-Referer": "http://localhost:5173",
                    "X-Title": "ProjetoProfessor",
                },
            ),
            "openai": FitaOpenAICompat(
                tape_id="openai",
                nome="OpenAI",
                base_url="https://api.openai.com/v1",
                api_key=config.openai_api_key,
                model=config.openai_model,
            ),
            "groq": FitaOpenAICompat(
                tape_id="groq",
                nome="Groq",
                base_url="https://api.groq.com/openai/v1",
                api_key=config.groq_api_key,
                model=config.groq_model,
            ),
            "claude": FitaClaude(
                api_key=config.claude_api_key,
                model=config.claude_model,
            ),
        }

    def obter_fita_nuvem_ativa(self) -> FitaIA:
        """Retorna a fita nuvem atualmente encaixada no deck B."""
        return self.fitas_nuvem.get(self.config.cloud_tape, self.fitas_nuvem["gemini"])

    async def status_completo(self) -> dict[str, Any]:
        """Retorna estado detalhado do Deck A (Ollama) e Deck B (Fitas Nuvem)."""
        status_ollama = await self.fita_local.status_detalhado()
        catalogo_nuvem = []
        for fita_id, fita in self.fitas_nuvem.items():
            catalogo_nuvem.append(
                {
                    "id": fita_id,
                    "nome": fita.nome,
                    "ativa": fita_id == self.config.cloud_tape,
                    "configurada": fita.configurada(),
                    "modelo": getattr(fita, "model", ""),
                }
            )
        return {
            "modo": self.config.brain_mode,
            "fita_nuvem_ativa": self.config.cloud_tape,
            "deck_local": status_ollama,
            "deck_nuvem": catalogo_nuvem,
        }

