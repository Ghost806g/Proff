from __future__ import annotations

from typing import Any, Optional

import httpx

from Cerebro.fitas.base import FitaIA

_PADROES_MODELOS_EMBEDDING = (
    "bge-m3",
    "nomic-embed",
    "mxbai-embed",
    "all-minilm",
    "snowflake-arctic-embed",
    "embed",
)


def _eh_modelo_embedding(nome: str) -> bool:
    baixo = nome.lower()
    return any(padrao in baixo for padrao in _PADROES_MODELOS_EMBEDDING)


class FitaOllama(FitaIA):
    """Fita local conectada ao servidor Ollama para chat offline e embeddings."""

    id = "ollama"
    nome = "Ollama Local"
    eh_local = True

    def __init__(
        self,
        base_url: str = "http://127.0.0.1:11434",
        chat_model: str = "auto",
        embed_model: str = "bge-m3",
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.chat_model_config = (chat_model or "auto").strip()
        self.embed_model_config = (embed_model or "bge-m3").strip()
        self._ultimo_modelo_chat: Optional[str] = None

    def configurada(self) -> bool:
        return bool(self.base_url)

    async def listar_modelos(self) -> list[dict[str, Any]]:
        """Consulta /api/tags no Ollama local. Retorna lista vazia se offline."""
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                resp = await client.get(f"{self.base_url}/api/tags")
                if resp.status_code != 200:
                    return []
                modelos = resp.json().get("models", [])
                return modelos if isinstance(modelos, list) else []
        except Exception:
            return []

    def selecionar_modelo_chat_de_lista(
        self, modelos: list[dict[str, Any]]
    ) -> Optional[str]:
        """Seleciona o modelo de chat conforme config ou escolhe o maior (~12GB) em modo auto."""
        nomes = [str(m.get("name") or "") for m in modelos if m.get("name")]
        if self.chat_model_config and self.chat_model_config.lower() != "auto":
            if self.chat_model_config in nomes or not nomes:
                return self.chat_model_config
            # Tenta match sem tag (:latest)
            alvo_base = self.chat_model_config.split(":")[0]
            for nome in nomes:
                if nome.split(":")[0] == alvo_base:
                    return nome
            return self.chat_model_config

        candidatos = [
            m for m in modelos if m.get("name") and not _eh_modelo_embedding(str(m["name"]))
        ]
        if not candidatos:
            return None
        candidatos.sort(key=lambda m: int(m.get("size") or 0), reverse=True)
        return str(candidatos[0]["name"])

    def selecionar_modelo_embedding_de_lista(
        self, modelos: list[dict[str, Any]]
    ) -> Optional[str]:
        """Seleciona o modelo de embedding instalado no Ollama."""
        nomes = [str(m.get("name") or "") for m in modelos if m.get("name")]
        if not nomes:
            return None

        alvo_base = self.embed_model_config.split(":")[0].lower()
        for nome in nomes:
            if nome.lower() == self.embed_model_config.lower():
                return nome
            if nome.split(":")[0].lower() == alvo_base:
                return nome

        for nome in nomes:
            if _eh_modelo_embedding(nome):
                return nome
        return None

    async def status_detalhado(self) -> dict[str, Any]:
        """Retorna disponibilidade, modelos instalados e modelo selecionado automaticamente."""
        modelos = await self.listar_modelos()
        online = len(modelos) > 0
        if not online:
            # Verifica se o daemon responde mesmo sem modelos baixados
            try:
                async with httpx.AsyncClient(timeout=1.5) as client:
                    resp = await client.get(f"{self.base_url}/api/version")
                    online = resp.status_code == 200
            except Exception:
                online = False

        chat_selecionado = self.selecionar_modelo_chat_de_lista(modelos) or (
            self.chat_model_config if self.chat_model_config != "auto" else None
        )
        embed_selecionado = self.selecionar_modelo_embedding_de_lista(modelos)

        return {
            "online": online,
            "base_url": self.base_url,
            "modelos": [
                {
                    "name": m.get("name"),
                    "size_gb": round(float(m.get("size") or 0) / (1024**3), 2),
                }
                for m in modelos
                if m.get("name")
            ],
            "chat_selecionado": chat_selecionado,
            "embed_selecionado": embed_selecionado,
        }

    async def gerar_embedding(self, texto: str) -> Optional[list[float]]:
        """Gera embedding vetorial usando /api/embed (com fallback /api/embeddings)."""
        modelos = await self.listar_modelos()
        modelo_embed = self.selecionar_modelo_embedding_de_lista(modelos)
        if not modelo_embed:
            return None

        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.post(
                    f"{self.base_url}/api/embed",
                    json={"model": modelo_embed, "input": texto[:4000]},
                )
                if resp.status_code == 200:
                    dados = resp.json()
                    embeddings = dados.get("embeddings")
                    if isinstance(embeddings, list) and embeddings and isinstance(embeddings[0], list):
                        return [float(x) for x in embeddings[0]]

                # Fallback para versões anteriores do Ollama
                resp_leg = await client.post(
                    f"{self.base_url}/api/embeddings",
                    json={"model": modelo_embed, "prompt": texto[:4000]},
                )
                if resp_leg.status_code == 200:
                    emb = resp_leg.json().get("embedding")
                    if isinstance(emb, list) and emb:
                        return [float(x) for x in emb]
        except Exception:
            return None
        return None

    async def gerar(
        self,
        system_prompt: str,
        messages: list[dict[str, str]],
        json_schema: Optional[dict[str, Any]] = None,
        temperature: float = 0.35,
    ) -> tuple[str, str]:
        modelos = await self.listar_modelos()
        modelo = self.selecionar_modelo_chat_de_lista(modelos) or self._ultimo_modelo_chat
        if not modelo:
            raise RuntimeError(
                "Nenhum modelo de chat encontrado no Ollama local. Verifique se o Ollama está rodando e possui um modelo baixado."
            )
        self._ultimo_modelo_chat = modelo

        payload: dict[str, Any] = {
            "model": modelo,
            "messages": [{"role": "system", "content": system_prompt}, *messages],
            "stream": False,
            "keep_alive": "30m",
            "options": {"temperature": temperature, "num_predict": 650, "num_ctx": 4096},
        }
        if json_schema is not None and json_schema.get("strict_json"):
            payload["format"] = "json"

        async with httpx.AsyncClient(timeout=45.0) as client:
            resp = await client.post(f"{self.base_url}/api/chat", json=payload)
            if resp.status_code >= 400 and "format" in payload:
                payload.pop("format", None)
                resp = await client.post(f"{self.base_url}/api/chat", json=payload)

            resp.raise_for_status()
            dados = resp.json()
            conteudo = str(dados.get("message", {}).get("content") or "").strip()
            if not conteudo:
                raise RuntimeError("Ollama retornou resposta vazia.")
            return conteudo, modelo

