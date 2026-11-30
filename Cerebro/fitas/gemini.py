from __future__ import annotations

import asyncio
from typing import Any, Optional

from google import genai

from Cerebro.fitas.base import FitaIA


def _formatar_historico_para_input(messages: list[dict[str, str]]) -> str:
    """Converte turnos de conversa em entrada limpa para a Interactions API stateless."""
    if not messages:
        return ""
    if len(messages) == 1:
        return messages[0].get("content", "")

    linhas: list[str] = ["Histórico recente da sala de aula:"]
    for msg in messages[:-1]:
        papel = "Aluno" if msg.get("role") == "user" else "Professor"
        linhas.append(f"- {papel}: {msg.get('content', '')}")
    linhas.append("")
    linhas.append(f"Pergunta atual do Aluno:\n{messages[-1].get('content', '')}")
    return "\n".join(linhas)


class FitaGemini(FitaIA):
    """Fita Nuvem Google Gemini usando o SDK google-genai e a Interactions API."""

    id = "gemini"
    nome = "Google Gemini"
    eh_local = False

    MODELOS_SUGERIDOS = [
        "gemini-4-hydrogen",
        "gemini-4-argon",
        "gemini-3.5-flash-lite",
    ]

    def __init__(
        self,
        api_key: str = "",
        model: str = "gemini-4-hydrogen",
    ) -> None:
        self.api_key = (api_key or "").strip()
        self.model = (model or "gemini-4-hydrogen").strip()

    def configurada(self) -> bool:
        return bool(self.api_key)

    def _chamar_sincrono(
        self,
        system_prompt: str,
        entrada: str,
        json_schema: Optional[dict[str, Any]],
    ) -> str:
        client = genai.Client(api_key=self.api_key)
        kwargs: dict[str, Any] = {
            "model": self.model,
            "input": entrada,
            "system_instruction": system_prompt,
            "store": False,
        }
        if json_schema is not None:
            kwargs["response_format"] = {
                "type": "text",
                "mime_type": "application/json",
                "schema": json_schema,
            }

        interaction = client.interactions.create(**kwargs)
        texto = (interaction.output_text or "").strip()
        if not texto:
            raise RuntimeError("Gemini retornou output_text vazio.")
        return texto

    async def gerar(
        self,
        system_prompt: str,
        messages: list[dict[str, str]],
        json_schema: Optional[dict[str, Any]] = None,
        temperature: float = 0.35,
    ) -> tuple[str, str]:
        if not self.configurada():
            raise RuntimeError("GEMINI_API_KEY não configurada.")

        entrada = _formatar_historico_para_input(messages)
        texto = await asyncio.to_thread(
            self._chamar_sincrono,
            system_prompt,
            entrada,
            json_schema,
        )
        return texto, self.model

