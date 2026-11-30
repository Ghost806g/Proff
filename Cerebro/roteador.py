from __future__ import annotations

import re
from typing import TYPE_CHECKING, Optional

from Biblioteca.gerenciador import GerenciadorBiblioteca
from Cerebro.fitas.base import FitaIA
from Cerebro.fitas.toca_fitas import TocaFitas
from Cerebro.modelos import (
    AcaoRapidaPedagogica,
    PedidoAula,
    RespostaProfessor,
    esquema_json_plano_resposta,
)
from Cerebro.pedagogia import (
    construir_system_prompt,
    interpretar_resposta_llm,
    montar_resposta_offline_biblioteca,
)

if TYPE_CHECKING:
    from Materias.carregador import Materia, ModuloMateria


_PADROES_PROFUNDOS = (
    "explique",
    "explica",
    "aprofunde",
    "detalhe",
    "compare",
    "diferença",
    "diferenca",
    "passo a passo",
    "diagrama",
    "implemente",
    "código",
    "codigo",
    "por que",
    "porque",
    "como funciona",
    "analogia",
    "plano de aula",
    "demonstre",
    "prova",
    "derive",
)

_PADROES_LEVES = (
    "oi",
    "olá",
    "ola",
    "tudo bem",
    "resuma",
    "resumo",
    "o que é",
    "o que e",
    "defina",
    "quiz",
    "pergunta",
    "teste rápido",
    "teste rapido",
    "dica",
)


class RoteadorCerebro:
    """Divide tarefas entre a Fita Local (Ollama) e a Fita Nuvem ativa com fallback seguro."""

    def __init__(
        self,
        toca_fitas: TocaFitas,
        biblioteca: GerenciadorBiblioteca,
    ) -> None:
        self.toca_fitas = toca_fitas
        self.biblioteca = biblioteca

    def classificar_tarefa(
        self,
        mensagem: str,
        acao_rapida: Optional[AcaoRapidaPedagogica] = None,
    ) -> str:
        """Classifica o pedido do aluno como 'leve' (ideal para Ollama) ou 'profunda' (nuvem)."""
        if acao_rapida in {"resumo_rapido", "passar_quiz"}:
            return "leve"
        if acao_rapida in {"analogia", "desenhar_lousa", "exemplo_codigo"}:
            return "profunda"

        texto = re.sub(r"\s+", " ", mensagem.lower()).strip()
        palavras = texto.split()

        if any(p in texto for p in _PADROES_PROFUNDOS):
            return "profunda"
        if len(palavras) >= 14:
            return "profunda"
        if any(p in texto for p in _PADROES_LEVES) or len(palavras) <= 5:
            return "leve"
        return "profunda"

    def _ordem_fitas(self, tarefa: str) -> list[FitaIA]:
        modo = self.toca_fitas.config.brain_mode
        fita_local = self.toca_fitas.fita_local
        fita_nuvem = self.toca_fitas.obter_fita_nuvem_ativa()

        if modo == "local":
            return [fita_local]

        if modo == "cloud":
            ordem: list[FitaIA] = []
            if fita_nuvem.configurada():
                ordem.append(fita_nuvem)
            ordem.append(fita_local)
            return ordem

        # Modo Híbrido: tarefas leves no Ollama local; profundas na Fita Nuvem (com fallback cruzado)
        if tarefa == "leve":
            ordem = [fita_local]
            if fita_nuvem.configurada():
                ordem.append(fita_nuvem)
            return ordem

        ordem = []
        if fita_nuvem.configurada():
            ordem.append(fita_nuvem)
        ordem.append(fita_local)
        return ordem

    async def processar_turno(
        self,
        pedido: PedidoAula,
        materia: "Materia",
        modulo: Optional["ModuloMateria"],
        conteudo_modulo: str = "",
        historico: Optional[list[dict[str, str]]] = None,
    ) -> RespostaProfessor:
        """Executa RAG na Biblioteca, roteia para a fita ideal e devolve resposta estruturada."""
        modo = self.toca_fitas.config.brain_mode
        tarefa = self.classificar_tarefa(pedido.mensagem, pedido.acao_rapida)

        # Consulta Biblioteca priorizando os termos exatos da dúvida do aluno
        query_busca = pedido.mensagem.strip()
        if len(query_busca.split()) <= 2 and modulo:
            query_busca = f"{pedido.mensagem} {modulo.titulo}"

        resultados = await self.biblioteca.buscar_contexto(
            query=query_busca,
            materia=materia,
            limite=5,
            usar_online=False,
            embedder=None,
        )

        system_prompt = construir_system_prompt(
            materia=materia,
            modulo=modulo,
            resultados_biblioteca=resultados,
            conteudo_modulo=conteudo_modulo,
            acao_rapida=pedido.acao_rapida,
        )

        mensagens_chat = [
            {"role": m["role"], "content": m["content"]}
            for m in (historico or [])[-6:]
            if m.get("role") in {"user", "assistant"} and m.get("content")
        ]
        mensagens_chat.append({"role": "user", "content": pedido.mensagem})

        schema = esquema_json_plano_resposta()
        ordem = self._ordem_fitas(tarefa)
        erros: list[str] = []

        for idx, fita in enumerate(ordem):
            try:
                texto_bruto, modelo_usado = await fita.gerar(
                    system_prompt=system_prompt,
                    messages=mensagens_chat,
                    json_schema=schema,
                )
                nota_fallback = ""
                if idx > 0 and erros:
                    nota_fallback = f"Fallback automático para {fita.nome} ({erros[0]})."
                return interpretar_resposta_llm(
                    texto_bruto=texto_bruto,
                    materia=materia,
                    modulo=modulo,
                    resultados=resultados,
                    provedor=fita.id,
                    modelo=modelo_usado,
                    tarefa=tarefa,
                    observacao_sistema=nota_fallback,
                )
            except Exception as exc:
                erros.append(f"{fita.nome}: {exc}")

        motivo = " | ".join(erros) if erros else "Nenhuma fita de IA disponível."
        return montar_resposta_offline_biblioteca(
            mensagem=pedido.mensagem,
            materia=materia,
            modulo=modulo,
            resultados=resultados,
            motivo=motivo,
            conteudo_modulo=conteudo_modulo,
        )

