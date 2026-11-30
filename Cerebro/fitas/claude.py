from __future__ import annotations

from typing import Any, Optional

import httpx

from Cerebro.fitas.base import FitaIA


class FitaClaude(FitaIA):
    """Fita Nuvem Anthropic Claude usando a API Messages oficial."""

    id = "claude"
    nome = "Anthropic Claude"
    eh_local = False

    API_URL = "https://api.anthropic.com/v1/messages"

    def __init__(
        self,
        api_key: str = "",
        model: str = "claude-sonnet-4-20250514",
    ) -> None:
        self.api_key = (api_key or "").strip()
        self.model = (model or "claude-sonnet-4-20250514").strip()

    def configurada(self) -> bool:
        return bool(self.api_key and self.model)

    async def gerar(
        self,
        system_prompt: str,
        messages: list[dict[str, str]],
        json_schema: Optional[dict[str, Any]] = None,
        temperature: float = 0.35,
    ) -> tuple[str, str]:
        if not self.configurada():
            raise RuntimeError("CLAUDE_API_KEY não configurada.")

        headers = {
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.model,
            "max_tokens": 2048,
            "temperature": temperature,
            "system": system_prompt,
            "messages": [
                {
                    "role": "assistant" if m.get("role") == "assistant" else "user",
                    "content": m.get("content", ""),
                }
                for m in messages
            ],
        }

        async with httpx.AsyncClient(timeout=45.0) as client:
            resp = await client.post(self.API_URL, headers=headers, json=payload)
            resp.raise_for_status()
            dados = resp.json()
            blocos = dados.get("content") or []
            textos = [
                str(b.get("text") or "")
                for b in blocos
                if isinstance(b, dict) and b.get("type") == "text"
            ]
            resultado = "\n".join(textos).strip()
            if not resultado:
                raise RuntimeError("Claude retornou resposta vazia.")
            return resultado, self.model

