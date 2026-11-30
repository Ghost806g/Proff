from __future__ import annotations

from typing import Any, Optional

import httpx

from Cerebro.fitas.base import FitaIA


class FitaOpenAICompat(FitaIA):
    """Adaptador unificado para APIs compatíveis com OpenAI (OpenRouter, OpenAI, Groq)."""

    eh_local = False

    def __init__(
        self,
        tape_id: str,
        nome: str,
        base_url: str,
        api_key: str = "",
        model: str = "",
        extra_headers: Optional[dict[str, str]] = None,
    ) -> None:
        self.id = tape_id
        self.nome = nome
        self.base_url = base_url.rstrip("/")
        self.api_key = (api_key or "").strip()
        self.model = (model or "").strip()
        self.extra_headers = extra_headers or {}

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
            raise RuntimeError(f"API Key ou modelo não configurados para a fita {self.nome}.")

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            **self.extra_headers,
        }
        payload: dict[str, Any] = {
            "model": self.model,
            "messages": [{"role": "system", "content": system_prompt}, *messages],
            "temperature": temperature,
        }
        if json_schema is not None:
            payload["response_format"] = {"type": "json_object"}

        async with httpx.AsyncClient(timeout=45.0) as client:
            resp = await client.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=payload,
            )
            if resp.status_code >= 400 and "response_format" in payload:
                # Alguns modelos no OpenRouter não aceitam response_format json_object
                payload.pop("response_format", None)
                resp = await client.post(
                    f"{self.base_url}/chat/completions",
                    headers=headers,
                    json=payload,
                )

            resp.raise_for_status()
            dados = resp.json()
            choices = dados.get("choices") or []
            if not choices:
                raise RuntimeError(f"{self.nome} retornou resposta sem choices.")
            texto = str(choices[0].get("message", {}).get("content") or "").strip()
            if not texto:
                raise RuntimeError(f"{self.nome} retornou conteúdo vazio.")
            return texto, self.model

