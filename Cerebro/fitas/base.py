from __future__ import annotations

import json
import re
from abc import ABC, abstractmethod
from typing import Any, Optional


def extrair_json_estruturado(texto: str) -> Optional[dict[str, Any]]:
    """Extrai um objeto JSON de respostas de LLM com ou sem cercas Markdown."""
    limpo = (texto or "").strip()
    if not limpo:
        return None

    # Remove cerca inicial/final ```json ... ```
    sem_cerca = re.sub(r"^```(?:json)?\s*", "", limpo, flags=re.IGNORECASE)
    sem_cerca = re.sub(r"\s*```$", "", sem_cerca).strip()

    for candidato in (sem_cerca, limpo):
        try:
            obj = json.loads(candidato)
            if isinstance(obj, dict):
                return obj
        except Exception:
            pass

    # Busca o primeiro bloco {...} balanceado fora de strings
    inicio = sem_cerca.find("{")
    if inicio == -1:
        return None

    profundidade = 0
    em_string = False
    escapado = False
    for idx in range(inicio, len(sem_cerca)):
        ch = sem_cerca[idx]
        if escapado:
            escapado = False
            continue
        if ch == "\\" and em_string:
            escapado = True
            continue
        if ch == '"':
            em_string = not em_string
            continue
        if em_string:
            continue
        if ch == "{":
            profundidade += 1
        elif ch == "}":
            profundidade -= 1
            if profundidade == 0:
                trecho = sem_cerca[inicio : idx + 1]
                try:
                    obj = json.loads(trecho)
                    if isinstance(obj, dict):
                        return obj
                except Exception:
                    return None
    return None


class FitaIA(ABC):
    """Interface padrão de uma 'fita' no Toca-Fitas do Cérebro."""

    id: str
    nome: str
    eh_local: bool = False

    @abstractmethod
    def configurada(self) -> bool:
        """Indica se a fita possui chave/endereço válido para tentativa de uso."""

    @abstractmethod
    async def gerar(
        self,
        system_prompt: str,
        messages: list[dict[str, str]],
        json_schema: Optional[dict[str, Any]] = None,
        temperature: float = 0.35,
    ) -> tuple[str, str]:
        """Executa geração e retorna (texto_resposta, modelo_usado)."""

