from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Literal, Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

ModoCerebro = Literal["hybrid", "local", "cloud"]
FitaNuvemId = Literal["gemini", "openrouter", "openai", "groq", "claude"]

RAIZ_PROJETO = Path(__file__).resolve().parent.parent
ARQUIVO_ENV_PADRAO = RAIZ_PROJETO / ".env"
ARQUIVO_CONFIG_USUARIO_PADRAO = Path(__file__).resolve().parent / "memoria" / "config_usuario.json"

CAMPOS_CHAVES_SECRETAS = (
    "gemini_api_key",
    "openrouter_api_key",
    "openai_api_key",
    "groq_api_key",
    "claude_api_key",
    "github_token",
)


def mascarar_chave(valor: str) -> str:
    """Mascara chaves de API para exibição segura na interface."""
    limpo = (valor or "").strip()
    if not limpo:
        return ""
    if len(limpo) <= 8:
        return "*" * len(limpo)
    return f"{limpo[:4]}...{limpo[-4:]}"


class ConfigSistema(BaseSettings):
    """Configuração central do Toca-Fitas do Cérebro e dos plugins da Biblioteca."""

    model_config = SettingsConfigDict(
        env_file=str(ARQUIVO_ENV_PADRAO),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    brain_mode: ModoCerebro = "hybrid"

    ollama_base_url: str = "http://127.0.0.1:11434"
    ollama_chat_model: str = "auto"
    ollama_embed_model: str = "bge-m3"

    cloud_tape: FitaNuvemId = "gemini"

    gemini_api_key: str = ""
    gemini_model: str = "gemini-4-hydrogen"

    openrouter_api_key: str = ""
    openrouter_model: str = "deepseek/deepseek-chat"

    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"

    groq_api_key: str = ""
    groq_model: str = "llama-3.3-70b-versatile"

    claude_api_key: str = ""
    claude_model: str = "claude-sonnet-4-20250514"

    kiwix_base_url: str = "http://127.0.0.1:8888"
    github_token: str = ""

    config_json_path: Path = Field(default=ARQUIVO_CONFIG_USUARIO_PADRAO, exclude=True)

    def aplicar_overrides_salvos(self) -> "ConfigSistema":
        """Sobrescreve campos com o arquivo config_usuario.json persistido pela UI."""
        if not self.config_json_path.exists():
            return self
        try:
            dados = json.loads(self.config_json_path.read_text(encoding="utf-8"))
        except Exception:
            return self

        if not isinstance(dados, dict):
            return self

        campos_validos = set(type(self).model_fields.keys()) - {"config_json_path"}
        atualizacoes = {k: v for k, v in dados.items() if k in campos_validos and v is not None}
        if atualizacoes:
            atualizado = self.model_copy(update=atualizacoes)
            return atualizado
        return self

    def atualizar_e_salvar(self, alteracoes: dict[str, Any]) -> "ConfigSistema":
        """Aplica atualizações não vazias de chaves e salva em config_usuario.json."""
        campos_validos = set(type(self).model_fields.keys()) - {"config_json_path"}
        limpos: dict[str, Any] = {}
        for chave, valor in alteracoes.items():
            if chave not in campos_validos or valor is None:
                continue
            # Evita apagar uma chave já salva se o frontend enviar string vazia ou mascarada
            if chave in CAMPOS_CHAVES_SECRETAS and isinstance(valor, str):
                texto = valor.strip()
                if not texto or "..." in texto:
                    continue
                limpos[chave] = texto
            else:
                limpos[chave] = valor

        novo = self.model_copy(update=limpos)

        self.config_json_path.parent.mkdir(parents=True, exist_ok=True)
        persistir = {
            campo: getattr(novo, campo)
            for campo in campos_validos
        }
        self.config_json_path.write_text(
            json.dumps(persistir, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        return novo

    def exportar_seguro(self) -> dict[str, Any]:
        """Exporta configurações com chaves mascaradas e indicadores booleanos."""
        return {
            "brain_mode": self.brain_mode,
            "ollama_base_url": self.ollama_base_url,
            "ollama_chat_model": self.ollama_chat_model,
            "ollama_embed_model": self.ollama_embed_model,
            "cloud_tape": self.cloud_tape,
            "gemini_model": self.gemini_model,
            "gemini_configurada": bool(self.gemini_api_key.strip()),
            "gemini_api_key_mascara": mascarar_chave(self.gemini_api_key),
            "openrouter_model": self.openrouter_model,
            "openrouter_configurada": bool(self.openrouter_api_key.strip()),
            "openrouter_api_key_mascara": mascarar_chave(self.openrouter_api_key),
            "openai_model": self.openai_model,
            "openai_configurada": bool(self.openai_api_key.strip()),
            "openai_api_key_mascara": mascarar_chave(self.openai_api_key),
            "groq_model": self.groq_model,
            "groq_configurada": bool(self.groq_api_key.strip()),
            "groq_api_key_mascara": mascarar_chave(self.groq_api_key),
            "claude_model": self.claude_model,
            "claude_configurada": bool(self.claude_api_key.strip()),
            "claude_api_key_mascara": mascarar_chave(self.claude_api_key),
            "kiwix_base_url": self.kiwix_base_url,
            "github_token_configurado": bool(self.github_token.strip()),
            "github_token_mascara": mascarar_chave(self.github_token),
        }


def carregar_config(
    config_json_path: Optional[Path] = None,
    env_file: Optional[Path] = None,
) -> ConfigSistema:
    """Carrega configuração a partir do .env e do JSON persistido do usuário."""
    kwargs: dict[str, Any] = {}
    if env_file is not None:
        kwargs["_env_file"] = str(env_file)
    if config_json_path is not None:
        kwargs["config_json_path"] = config_json_path
    cfg = ConfigSistema(**kwargs)
    return cfg.aplicar_overrides_salvos()
