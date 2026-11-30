from __future__ import annotations

import base64
import re
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any, Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from Biblioteca.gerenciador import GerenciadorBiblioteca
from Cerebro.config import ConfigSistema, carregar_config
from Cerebro.executor_codigo import executar_codigo_interativo
from Cerebro.fitas.toca_fitas import TocaFitas
from Cerebro.memoria import MemoriaSala
from Cerebro.modelos import (
    LousaConteudo,
    PedidoAula,
    QuizLousa,
    RespostaQuizRequest,
    ConfigUpdateRequest,
)
from Cerebro.roteador import RoteadorCerebro
from Materias.carregador import CarregadorMaterias
from Materias.simulados import obter_simulado_materia


class ContextoApp:
    """Agrupa os serviços principais da aplicação para injeção e testes."""

    def __init__(
        self,
        materias_dir: Optional[Path] = None,
        biblioteca_db_path: Optional[Path] = None,
        sessoes_db_path: Optional[Path] = None,
        config_json_path: Optional[Path] = None,
        pasta_zim: Optional[Path] = None,
    ) -> None:
        self.config: ConfigSistema = carregar_config(config_json_path=config_json_path)
        self.carregador = CarregadorMaterias(base_dir=materias_dir)
        self.biblioteca = GerenciadorBiblioteca(
            carregador_materias=self.carregador,
            db_path=biblioteca_db_path,
            kiwix_base_url=self.config.kiwix_base_url,
            github_token=self.config.github_token,
            pasta_zim=pasta_zim,
        )
        self.toca_fitas = TocaFitas(self.config)
        self.memoria = MemoriaSala(db_path=sessoes_db_path)
        self.roteador = RoteadorCerebro(self.toca_fitas, self.biblioteca)


def criar_app(
    materias_dir: Optional[Path] = None,
    biblioteca_db_path: Optional[Path] = None,
    sessoes_db_path: Optional[Path] = None,
    config_json_path: Optional[Path] = None,
    pasta_zim: Optional[Path] = None,
) -> FastAPI:
    """Constrói e configura a instância FastAPI do ProjetoProfessor."""
    ctx = ContextoApp(
        materias_dir=materias_dir,
        biblioteca_db_path=biblioteca_db_path,
        sessoes_db_path=sessoes_db_path,
        config_json_path=config_json_path,
        pasta_zim=pasta_zim,
    )

    @asynccontextmanager
    async def lifespan(_app: FastAPI):
        ctx.biblioteca.inicializar()
        ctx.biblioteca.plugin_slides.preparar_todos_os_slides()
        yield

    app = FastAPI(
        title="ProjetoProfessor API",
        version="0.1.0",
        description="Backend do Tutor Educacional Híbrido (Cérebro + Biblioteca + Matérias).",
        lifespan=lifespan,
    )
    app.state.ctx = ctx

    app.mount(
        "/api/midia/slides",
        StaticFiles(directory=str(ctx.biblioteca.plugin_slides.pasta_renderizados)),
        name="midia_slides",
    )
    app.mount(
        "/api/midia/pdfs",
        StaticFiles(directory=str(ctx.biblioteca.plugin_slides.pasta_pdfs)),
        name="midia_pdfs",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=[
            "http://localhost:5173",
            "http://127.0.0.1:5173",
            "http://localhost:4173",
            "tauri://localhost",
            "http://tauri.localhost",
        ],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/api/saude")
    async def saude() -> dict[str, Any]:
        status_fitas = await ctx.toca_fitas.status_completo()
        plugins = await ctx.biblioteca.status_plugins()
        return {
            "status": "ok",
            "versao": "0.1.0",
            "total_materias": len(ctx.carregador.listar_materias()),
            "modo_cerebro": status_fitas["modo"],
            "ollama_online": status_fitas["deck_local"]["online"],
            "ollama_modelo_chat": status_fitas["deck_local"]["chat_selecionado"],
            "fita_nuvem_ativa": status_fitas["fita_nuvem_ativa"],
            "plugins": [p.model_dump() for p in plugins],
        }

    @app.get("/api/materias")
    async def listar_materias(sessao_id: str = Query("padrao")) -> dict[str, Any]:
        materias = ctx.carregador.listar_materias()
        itens = []
        for mat in materias:
            progresso = ctx.memoria.obter_progresso_materia(sessao_id, mat.id)
            itens.append(
                {
                    **mat.model_dump(),
                    "progresso": progresso,
                }
            )
        return {"materias": itens}

    @app.get("/api/materias/{materia_id}")
    async def obter_materia(
        materia_id: str, sessao_id: str = Query("padrao")
    ) -> dict[str, Any]:
        materia = ctx.carregador.obter_materia(materia_id)
        if not materia:
            raise HTTPException(status_code=404, detail="Matéria não encontrada.")
        progresso = ctx.memoria.obter_progresso_materia(sessao_id, materia_id)
        return {"materia": materia.model_dump(), "progresso": progresso}

    @app.get("/api/materias/{materia_id}/simulado")
    async def obter_simulado(materia_id: str) -> dict[str, Any]:
        materia = ctx.carregador.obter_materia(materia_id)
        if not materia:
            raise HTTPException(status_code=404, detail="Matéria não encontrada.")
        questoes = obter_simulado_materia(materia_id)
        return {
            "materia_id": materia_id,
            "titulo": f"Simulado Oficial — {materia.nome} (20 Questões A–E)",
            "total_questoes": len(questoes),
            "questoes": questoes,
        }

    @app.get("/api/materias/{materia_id}/apostila")
    async def obter_apostila_completa(materia_id: str) -> dict[str, Any]:
        materia = ctx.carregador.obter_materia(materia_id)
        if not materia:
            raise HTTPException(status_code=404, detail="Matéria não encontrada.")
        modulos_completos = []
        for mod in materia.modulos:
            md = ctx.carregador.ler_conteudo_modulo(materia_id, mod.id)
            modulos_completos.append(
                {
                    **mod.model_dump(),
                    "conteudo_markdown": md or mod.resumo,
                }
            )
        questoes = obter_simulado_materia(materia_id)
        return {
            "materia": materia.model_dump(),
            "modulos_completos": modulos_completos,
            "questoes_simulado": questoes,
        }

    class ImportarPdfSlideRequest(BaseModel):
        nome_arquivo: str
        pdf_base64: str

    @app.get("/api/slides/{materia_id}/{modulo_id}")
    async def obter_slides_e_imagens_modulo(
        materia_id: str, modulo_id: str
    ) -> dict[str, Any]:
        slides = ctx.biblioteca.plugin_slides.obter_slides_modulo(materia_id, modulo_id)
        imagens = await ctx.biblioteca.plugin_slides.obter_imagens_ilustrativas(modulo_id)
        return {
            "materia_id": materia_id,
            "modulo_id": modulo_id,
            "total_slides": len(slides),
            "slides_reais": slides,
            "imagens_ilustrativas": imagens,
        }

    @app.post("/api/slides/{materia_id}/{modulo_id}/importar_pdf")
    async def importar_pdf_modulo(
        materia_id: str, modulo_id: str, req: ImportarPdfSlideRequest
    ) -> dict[str, Any]:
        try:
            raw_b64 = req.pdf_base64.split(",")[-1]
            conteudo = base64.b64decode(raw_b64)
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"Base64 inválido: {exc}") from exc

        slides = ctx.biblioteca.plugin_slides.importar_pdf_customizado(
            materia_id=materia_id,
            modulo_id=modulo_id,
            nome_arquivo=req.nome_arquivo,
            conteudo_bytes=conteudo,
        )
        return {
            "materia_id": materia_id,
            "modulo_id": modulo_id,
            "total_slides": len(slides),
            "slides_reais": slides,
        }

    @app.get("/api/materias/{materia_id}/modulos/{modulo_id}")
    async def obter_modulo(
        materia_id: str,
        modulo_id: str,
        sessao_id: str = Query("padrao"),
    ) -> dict[str, Any]:
        materia = ctx.carregador.obter_materia(materia_id)
        modulo = ctx.carregador.obter_modulo(materia_id, modulo_id)
        if not materia or not modulo:
            raise HTTPException(status_code=404, detail="Módulo não encontrado.")

        conteudo_md = ctx.carregador.ler_conteudo_modulo(materia_id, modulo_id)
        ctx.memoria.registrar_visita_modulo(sessao_id, materia_id, modulo_id)
        progresso = ctx.memoria.obter_progresso_materia(sessao_id, materia_id)

        quiz_lousa = None
        if modulo.quiz_inicial:
            quiz_lousa = QuizLousa(
                pergunta=modulo.quiz_inicial.pergunta,
                alternativas=modulo.quiz_inicial.alternativas,
                correta_indice=modulo.quiz_inicial.correta_indice,
                explicacao=modulo.quiz_inicial.explicacao,
            )

        quadro_inicial = LousaConteudo(
            titulo=f"{modulo.ordem}. {modulo.titulo}",
            subtitulo=f"{materia.nome} ({materia.codigo})",
            markdown=conteudo_md or modulo.resumo,
            codigo=modulo.exemplo_codigo,
            linguagem_codigo=modulo.linguagem_codigo,
            diagrama_mermaid=modulo.diagrama_padrao.strip(),
            quiz=quiz_lousa,
        )

        return {
            "materia_id": materia_id,
            "modulo": modulo.model_dump(),
            "conteudo_markdown": conteudo_md,
            "quadro_inicial": quadro_inicial.model_dump(),
            "progresso": progresso,
        }

    @app.post("/api/aula/perguntar")
    async def perguntar_aula(pedido: PedidoAula) -> dict[str, Any]:
        materia = ctx.carregador.obter_materia(pedido.materia_id)
        if not materia:
            raise HTTPException(status_code=404, detail="Matéria não encontrada.")

        modulo = (
            ctx.carregador.obter_modulo(pedido.materia_id, pedido.modulo_id)
            if pedido.modulo_id
            else None
        )
        conteudo_modulo = (
            ctx.carregador.ler_conteudo_modulo(pedido.materia_id, pedido.modulo_id)
            if pedido.modulo_id
            else ""
        )

        historico = ctx.memoria.obter_mensagens(pedido.sessao_id, pedido.materia_id, limite=12)

        resposta = await ctx.roteador.processar_turno(
            pedido=pedido,
            materia=materia,
            modulo=modulo,
            conteudo_modulo=conteudo_modulo,
            historico=historico,
        )

        ctx.memoria.registrar_mensagem(
            sessao_id=pedido.sessao_id,
            materia_id=pedido.materia_id,
            modulo_id=pedido.modulo_id,
            role="user",
            conteudo=pedido.mensagem,
        )
        ctx.memoria.registrar_mensagem(
            sessao_id=pedido.sessao_id,
            materia_id=pedido.materia_id,
            modulo_id=pedido.modulo_id,
            role="assistant",
            conteudo=resposta.fala,
            expressao=resposta.expressao,
            provedor=resposta.provedor_usado,
            modelo=resposta.modelo_usado,
            fontes=[f.model_dump() for f in resposta.fontes],
            sugestoes=resposta.sugestoes_proximos_passos,
        )
        ctx.memoria.registrar_quadro(
            sessao_id=pedido.sessao_id,
            materia_id=pedido.materia_id,
            modulo_id=pedido.modulo_id,
            lousa=resposta.lousa,
        )
        if pedido.modulo_id:
            ctx.memoria.registrar_visita_modulo(
                pedido.sessao_id, pedido.materia_id, pedido.modulo_id
            )

        progresso = ctx.memoria.obter_progresso_materia(pedido.sessao_id, pedido.materia_id)
        return {
            "resposta": resposta.model_dump(),
            "progresso": progresso,
        }

    @app.get("/api/aula/historico/{materia_id}")
    async def obter_historico(
        materia_id: str, sessao_id: str = Query("padrao")
    ) -> dict[str, Any]:
        if not ctx.carregador.obter_materia(materia_id):
            raise HTTPException(status_code=404, detail="Matéria não encontrada.")
        return {
            "mensagens": ctx.memoria.obter_mensagens(sessao_id, materia_id),
            "quadros": ctx.memoria.obter_quadros(sessao_id, materia_id),
            "progresso": ctx.memoria.obter_progresso_materia(sessao_id, materia_id),
        }

    @app.delete("/api/aula/historico/{materia_id}")
    async def limpar_historico(
        materia_id: str, sessao_id: str = Query("padrao")
    ) -> dict[str, Any]:
        if not ctx.carregador.obter_materia(materia_id):
            raise HTTPException(status_code=404, detail="Matéria não encontrada.")
        ctx.memoria.limpar_materia(sessao_id, materia_id)
        return {"ok": True}

    @app.post("/api/aula/quiz/responder")
    async def responder_quiz(req: RespostaQuizRequest) -> dict[str, Any]:
        if not ctx.carregador.obter_materia(req.materia_id):
            raise HTTPException(status_code=404, detail="Matéria não encontrada.")
        modulo_id = req.modulo_id or "geral"
        progresso = ctx.memoria.registrar_quiz(
            req.sessao_id, req.materia_id, modulo_id, req.acertou
        )
        return {
            "progresso": progresso,
            "expressao_professor": "celebrando" if req.acertou else "incentivando",
        }

    @app.get("/api/biblioteca/status")
    async def status_biblioteca() -> dict[str, Any]:
        plugins = await ctx.biblioteca.status_plugins()
        return {
            "plugins": [p.model_dump() for p in plugins],
            "arquivos_zim": ctx.biblioteca.plugin_kiwix.listar_arquivos_zim(),
            "pasta_zim": str(ctx.biblioteca.plugin_kiwix.pasta_zim),
        }

    @app.get("/api/biblioteca/buscar")
    async def buscar_biblioteca(
        q: str = Query(..., min_length=1),
        materia_id: Optional[str] = Query(None),
        limite: int = Query(6, ge=1, le=20),
        online: bool = Query(True),
    ) -> dict[str, Any]:
        materia = ctx.carregador.obter_materia(materia_id) if materia_id else None
        resultados = await ctx.biblioteca.buscar_contexto(
            query=q,
            materia=materia,
            limite=limite,
            usar_online=online,
            embedder=ctx.toca_fitas.fita_local.gerar_embedding,
        )
        return {
            "query": q,
            "resultados": [r.model_dump() for r in resultados],
        }

    @app.post("/api/biblioteca/sincronizar/{materia_id}")
    async def sincronizar_biblioteca(materia_id: str) -> dict[str, Any]:
        materia = ctx.carregador.obter_materia(materia_id)
        if not materia:
            raise HTTPException(status_code=404, detail="Matéria não encontrada.")
        resumo = await ctx.biblioteca.sincronizar_materia(
            materia,
            embedder=ctx.toca_fitas.fita_local.gerar_embedding,
        )
        plugins = await ctx.biblioteca.status_plugins()
        return {
            "materia_id": materia_id,
            "sincronizado": resumo,
            "plugins": [p.model_dump() for p in plugins],
        }

    @app.get("/api/cerebro/config")
    async def obter_config() -> dict[str, Any]:
        status_fitas = await ctx.toca_fitas.status_completo()
        return {
            "config": ctx.config.exportar_seguro(),
            "status_toca_fitas": status_fitas,
        }

    @app.post("/api/cerebro/config")
    async def atualizar_config(payload: ConfigUpdateRequest) -> dict[str, Any]:
        alteracoes = payload.model_dump(exclude_none=True)
        ctx.config = ctx.config.atualizar_e_salvar(alteracoes)
        ctx.toca_fitas.recarregar(ctx.config)
        ctx.biblioteca.atualizar_config(
            kiwix_base_url=ctx.config.kiwix_base_url,
            github_token=ctx.config.github_token,
        )
        status_fitas = await ctx.toca_fitas.status_completo()
        return {
            "config": ctx.config.exportar_seguro(),
            "status_toca_fitas": status_fitas,
        }

    class ExecutarCodigoRequest(BaseModel):
        codigo: str
        linguagem: str = "c"
        entrada_stdin: str = ""

    @app.post("/api/codigo/executar")
    async def executar_codigo(req: ExecutarCodigoRequest) -> dict[str, Any]:
        return executar_codigo_interativo(
            codigo=req.codigo,
            linguagem=req.linguagem,
            entrada_stdin=req.entrada_stdin,
        )

    class RegistrarSimuladoRequest(BaseModel):
        sessao_id: str = "padrao"
        modo: str = "prova"
        acertos: int
        total_questoes: int = 20
        tempo_segundos: int = 0
        temas_revisar: list[str] = []

    @app.get("/api/materias/{materia_id}/simulado/historico")
    async def obter_historico_simulados(
        materia_id: str, sessao_id: str = Query("padrao")
    ) -> dict[str, Any]:
        if not ctx.carregador.obter_materia(materia_id):
            raise HTTPException(status_code=404, detail="Matéria não encontrada.")
        historico = ctx.memoria.obter_historico_simulados(sessao_id, materia_id)
        return {"materia_id": materia_id, "historico": historico}

    @app.post("/api/materias/{materia_id}/simulado/resultado")
    async def salvar_resultado_simulado(
        materia_id: str, req: RegistrarSimuladoRequest
    ) -> dict[str, Any]:
        if not ctx.carregador.obter_materia(materia_id):
            raise HTTPException(status_code=404, detail="Matéria não encontrada.")
        registro = ctx.memoria.registrar_resultado_simulado(
            sessao_id=req.sessao_id,
            materia_id=materia_id,
            modo=req.modo,
            acertos=req.acertos,
            total_questoes=req.total_questoes,
            tempo_segundos=req.tempo_segundos,
            temas_revisar=req.temas_revisar,
        )
        historico = ctx.memoria.obter_historico_simulados(req.sessao_id, materia_id)
        return {"registro": registro, "historico": historico}

    class ExportarMarkdownRequest(BaseModel):
        materia_id: str
        modo: str = "apostila_completa"  # modulo_atual | apostila_completa | simulado_20
        modulo_id: Optional[str] = None
        incluir_gabarito: bool = True

    @app.post("/api/exportar/markdown")
    async def exportar_markdown_vscode(req: ExportarMarkdownRequest) -> dict[str, Any]:
        materia = ctx.carregador.obter_materia(req.materia_id)
        if not materia:
            raise HTTPException(status_code=404, detail="Matéria não encontrada.")

        pasta_saida = Path(__file__).resolve().parent.parent / "Exportados_Markdown"
        pasta_saida.mkdir(parents=True, exist_ok=True)

        linhas: list[str] = []
        slug_base = re.sub(r"[^a-zA-Z0-9_-]+", "_", f"{materia.codigo}_{req.modo}").strip("_")

        if req.modo == "modulo_atual" and req.modulo_id:
            mod = ctx.carregador.obter_modulo(req.materia_id, req.modulo_id)
            if not mod:
                raise HTTPException(status_code=404, detail="Módulo não encontrado.")
            slug_base = re.sub(
                r"[^a-zA-Z0-9_-]+", "_", f"{materia.codigo}_{mod.id}"
            ).strip("_")
            md_mod = ctx.carregador.ler_conteudo_modulo(req.materia_id, mod.id) or mod.resumo
            linhas.append(f"# {materia.codigo} — {mod.ordem}. {mod.titulo}\n")
            linhas.append(f"> **Disciplina:** {materia.nome} ({materia.codigo})  ")
            linhas.append(f"> **Resumo:** {mod.resumo}\n\n---\n")
            linhas.append(md_mod.strip() + "\n")
            if mod.exemplo_codigo.strip():
                linhas.append(f"\n## Código-Fonte Completo Comentado\n")
                linhas.append(f"```{mod.linguagem_codigo}\n{mod.exemplo_codigo.strip()}\n```\n")

        elif req.modo == "simulado_20":
            questoes = obter_simulado_materia(req.materia_id)
            letras = ["A", "B", "C", "D", "E"]
            linhas.append(f"# Simulado Oficial (20 Questões A–E) — {materia.nome} ({materia.codigo})\n")
            linhas.append(f"> **Total de Questões:** {len(questoes)}  ")
            linhas.append(f"> **Gabarito Comentado:** {'Incluído' if req.incluir_gabarito else 'Oculto (Folha de Prova)'}\n\n---\n")
            for q in questoes:
                linhas.append(f"## Questão {q['numero']} de {len(questoes)} · *{q['tema']}* ({q['dificuldade']})\n")
                linhas.append(f"{q['enunciado']}\n")
                if q.get("codigo_c"):
                    lang_q = "csharp" if req.materia_id == "modelos_linguagem_3" else ("c" if req.materia_id == "estruturas_de_dados_1" else "text")
                    linhas.append(f"\n```{lang_q}\n{q['codigo_c'].strip()}\n```\n")
                linhas.append("")
                for idx, alt in enumerate(q["alternativas"]):
                    letra = letras[idx] if idx < len(letras) else str(idx + 1)
                    linhas.append(f"- **({letra})** {alt}")
                linhas.append("")
                if req.incluir_gabarito:
                    letra_correta = letras[q["correta_indice"]]
                    linhas.append(f"### ✔ Gabarito Oficial: Alternativa ({letra_correta})\n")
                    linhas.append(f"{q['explicacao']}\n")
                    linhas.append(f"*Fonte: {q['fonte']}*\n")
                linhas.append("\n---\n")

        else:
            linhas.append(f"# Apostila Completa — {materia.nome} ({materia.codigo})\n")
            linhas.append(f"> **Descrição:** {materia.descricao}  ")
            linhas.append(f"> **Total de Módulos:** {len(materia.modulos)}\n\n---\n")
            for idx, mod in enumerate(materia.modulos):
                if idx > 0:
                    linhas.append('\n<div style="page-break-before: always;"></div>\n')
                md_mod = ctx.carregador.ler_conteudo_modulo(req.materia_id, mod.id) or mod.resumo
                linhas.append(f"# Módulo {mod.ordem}: {mod.titulo}\n")
                linhas.append(f"> **Resumo:** {mod.resumo}\n")
                linhas.append(md_mod.strip() + "\n")
                if mod.exemplo_codigo.strip():
                    linhas.append(f"\n## Laboratório de Código — Módulo {mod.ordem}\n")
                    linhas.append(f"```{mod.linguagem_codigo}\n{mod.exemplo_codigo.strip()}\n```\n")
                linhas.append("\n---\n")

        conteudo_final = "\n".join(linhas)
        nome_arquivo = f"{slug_base}.md"
        caminho_completo = pasta_saida / nome_arquivo
        caminho_completo.write_text(conteudo_final, encoding="utf-8")

        return {
            "ok": True,
            "nome_arquivo": nome_arquivo,
            "caminho_arquivo": str(caminho_completo),
            "conteudo_markdown": conteudo_final,
        }

    return app


app = criar_app()

