from __future__ import annotations

import sys
from pathlib import Path
from typing import Any
from unittest.mock import AsyncMock, patch

import pytest
from fastapi.testclient import TestClient

RAIZ = Path(__file__).resolve().parent.parent
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from Biblioteca.armazenamento import ArmazenamentoBiblioteca, similaridade_cosseno
from Biblioteca.base import DocumentoBiblioteca
from Biblioteca.gerenciador import GerenciadorBiblioteca
from Cerebro.api import criar_app
from Cerebro.config import ConfigSistema, carregar_config, mascarar_chave
from Cerebro.fitas.base import extrair_json_estruturado
from Cerebro.fitas.ollama import FitaOllama
from Cerebro.fitas.toca_fitas import TocaFitas
from Cerebro.modelos import PedidoAula
from Cerebro.roteador import RoteadorCerebro
from Materias.carregador import CarregadorMaterias


def test_carregador_materias_piloto() -> None:
    carregador = CarregadorMaterias()
    materias = carregador.listar_materias()
    ids = {m.id for m in materias}
    assert {
        "estruturas_de_dados_1",
        "redes_de_computadores_1",
        "modelos_linguagem_3",
    }.issubset(ids)

    for materia_id in (
        "estruturas_de_dados_1",
        "redes_de_computadores_1",
        "modelos_linguagem_3",
    ):
        mat = carregador.obter_materia(materia_id)
        assert mat is not None
        esperado = 6 if materia_id == "modelos_linguagem_3" else 7
        assert len(mat.modulos) == esperado
        assert len(mat.fontes_biblioteca.github_repos) >= 3
        assert len(mat.fontes_biblioteca.wikipedia_topicos) >= 5
        for mod in mat.modulos:
            conteudo = carregador.ler_conteudo_modulo(materia_id, mod.id)
            assert len(conteudo.strip()) > 100
            assert mod.quiz_inicial is not None
            if materia_id == "estruturas_de_dados_1":
                assert mod.linguagem_codigo == "c"
                assert "#include" in mod.exemplo_codigo or "void " in mod.exemplo_codigo


def test_armazenamento_fts5_e_similaridade_cosseno(tmp_path: Path) -> None:
    assert similaridade_cosseno([1.0, 0.0], [1.0, 0.0]) == pytest.approx(1.0)
    assert similaridade_cosseno([1.0, 0.0], [0.0, 1.0]) == pytest.approx(0.0)

    db = ArmazenamentoBiblioteca(db_path=tmp_path / "biblioteca.db")
    doc1 = DocumentoBiblioteca(
        id="doc:1",
        titulo="Pilha LIFO e Call Stack",
        conteudo="Uma pilha segue a disciplina Last In First Out com operacoes push e pop em O(1).",
        resumo="Disciplina LIFO",
        fonte="materias_local",
        materia_id="estruturas_de_dados_1",
    )
    doc2 = DocumentoBiblioteca(
        id="doc:2",
        titulo="Conceito Semantico Vetorial",
        conteudo="Conteudo sobre alocacao em memoria e ponteiros em linguagem C.",
        resumo="Ponteiros e memoria",
        fonte="github",
        materia_id="estruturas_de_dados_1",
    )
    db.upsert_documento(doc1, embedding=[0.9, 0.1, 0.0])
    db.upsert_documento(doc2, embedding=[0.1, 0.9, 0.0])

    # Busca textual FTS5
    res_fts = db.buscar_hibrido("pilha push pop", materia_id="estruturas_de_dados_1")
    assert res_fts
    assert res_fts[0].documento.id == "doc:1"

    # Busca vetorial favorecendo doc2 mesmo sem termos exatos no texto
    res_vec = db.buscar_hibrido(
        "consulta vetorial",
        query_embedding=[0.0, 1.0, 0.0],
        materia_id="estruturas_de_dados_1",
    )
    assert res_vec
    assert res_vec[0].documento.id == "doc:2"


@pytest.mark.asyncio
async def test_biblioteca_busca_com_mocks_kiwix_wiki_github(tmp_path: Path) -> None:
    carregador = CarregadorMaterias()
    ger = GerenciadorBiblioteca(
        carregador_materias=carregador,
        db_path=tmp_path / "bib_mock.db",
        pasta_zim=tmp_path / "kiwix",
    )
    total_local = ger.inicializar()
    assert total_local == 20
    assert (tmp_path / "kiwix" / "LEIA_ME.txt").exists()

    mat_rc = carregador.obter_materia("redes_de_computadores_1")
    assert mat_rc is not None

    doc_kiwix = DocumentoBiblioteca(
        id="kiwix:/A/TCP",
        titulo="Transmission Control Protocol (Kiwix)",
        conteudo="TCP realiza Three-Way Handshake com SYN, SYN-ACK e ACK para conexao confiavel.",
        resumo="Protocolo TCP offline",
        fonte="kiwix",
        url="http://127.0.0.1:8888/A/TCP",
        confianca=0.95,
        materia_id=mat_rc.id,
    )
    doc_wiki = DocumentoBiblioteca(
        id="wikipedia:TCP",
        titulo="TCP (Wikipédia)",
        conteudo="O TCP opera na camada de transporte garantindo entrega ordenada.",
        resumo="Resumo Wikipedia TCP",
        fonte="wikipedia",
        url="https://pt.wikipedia.org/wiki/TCP",
        confianca=0.90,
        materia_id=mat_rc.id,
    )
    doc_gh = DocumentoBiblioteca(
        id="github:alex/what-happens-when:README",
        titulo="alex/what-happens-when · README",
        conteudo="Passo a passo detalhado de DNS, socket TCP, Three-Way Handshake e HTTP.",
        resumo="Fluxo completo na Web",
        fonte="github",
        url="https://github.com/alex/what-happens-when",
        confianca=0.90,
        materia_id=mat_rc.id,
    )

    with (
        patch.object(ger.plugin_kiwix, "buscar", new=AsyncMock(return_value=[doc_kiwix])),
        patch.object(ger.plugin_wikipedia, "buscar", new=AsyncMock(return_value=[doc_wiki])),
        patch.object(ger.plugin_github, "buscar", new=AsyncMock(return_value=[doc_gh])),
    ):
        resultados = await ger.buscar_contexto(
            "Three-Way Handshake TCP", materia=mat_rc, limite=6, usar_online=True
        )
        fontes = {r.documento.fonte for r in resultados}
        assert "materias_local" in fontes
        assert "kiwix" in fontes


def test_toca_fitas_selecao_ollama_12gb_e_mascaramento(tmp_path: Path) -> None:
    fita = FitaOllama(chat_model="auto", embed_model="bge-m3")
    modelos_mock = [
        {"name": "bge-m3:latest", "size": 1_200_000_000},
        {"name": "qwen2.5:7b", "size": 4_700_000_000},
        {"name": "gemma3:12b", "size": 12_400_000_000},
        {"name": "nomic-embed-text:latest", "size": 274_000_000},
    ]
    assert fita.selecionar_modelo_chat_de_lista(modelos_mock) == "gemma3:12b"
    assert fita.selecionar_modelo_embedding_de_lista(modelos_mock) == "bge-m3:latest"

    assert mascarar_chave("AIzaSyABC123456789XYZ") == "AIza...9XYZ"
    assert mascarar_chave("") == ""

    cfg_path = tmp_path / "config_usuario.json"
    cfg = ConfigSistema(config_json_path=cfg_path, gemini_api_key="chave_secreta_12345")
    cfg = cfg.atualizar_e_salvar({"cloud_tape": "openrouter", "openrouter_api_key": "sk-or-v1-abcde9876"})

    toca = TocaFitas(cfg)
    assert toca.obter_fita_nuvem_ativa().id == "openrouter"
    for fita_id in ("gemini", "openrouter", "openai", "groq", "claude"):
        assert fita_id in toca.fitas_nuvem

    seguro = cfg.exportar_seguro()
    assert seguro["cloud_tape"] == "openrouter"
    assert seguro["gemini_configurada"] is True
    assert "chave_secreta" not in str(seguro)

    recarregada = carregar_config(config_json_path=cfg_path)
    assert recarregada.cloud_tape == "openrouter"


def test_parser_json_defensivo() -> None:
    bruto = 'Aqui está sua resposta:\n```json\n{"fala": "Olá!", "expressao": "explicando", "lousa": {"titulo": "Big-O", "markdown": "O(1)"}}\n```\nFim.'
    parsed = extrair_json_estruturado(bruto)
    assert parsed is not None
    assert parsed["lousa"]["titulo"] == "Big-O"
    assert extrair_json_estruturado("texto simples sem json") is None


@pytest.mark.asyncio
async def test_roteador_hibrido_e_fallback_automatico(tmp_path: Path) -> None:
    carregador = CarregadorMaterias()
    bib = GerenciadorBiblioteca(
        carregador_materias=carregador,
        db_path=tmp_path / "rot.db",
        pasta_zim=tmp_path / "kiwix",
    )
    bib.inicializar()

    cfg = ConfigSistema(
        config_json_path=tmp_path / "cfg.json",
        brain_mode="hybrid",
        cloud_tape="gemini",
        gemini_api_key="fake_key_para_teste",
    )
    toca = TocaFitas(cfg)
    roteador = RoteadorCerebro(toca, bib)

    assert roteador.classificar_tarefa("oi, resuma fila") == "leve"
    assert roteador.classificar_tarefa("explique passo a passo com diagrama como funciona o TCP") == "profunda"

    mat = carregador.obter_materia("estruturas_de_dados_1")
    assert mat is not None
    mod = mat.modulos[0]

    json_ok = '{"fala": "Fala teste!", "expressao": "escrevendo", "lousa": {"titulo": "Teste", "markdown": "**O(log n)**"}, "sugestoes_proximos_passos": ["Ver codigo"]}'

    # Simula Gemini falhando e fallback automático para Ollama local
    with (
        patch.object(toca.fitas_nuvem["gemini"], "gerar", new=AsyncMock(side_effect=RuntimeError("Sem rede"))),
        patch.object(toca.fita_local, "gerar", new=AsyncMock(return_value=(json_ok, "gemma3:12b"))),
        patch.object(toca.fita_local, "gerar_embedding", new=AsyncMock(return_value=None)),
    ):
        resp = await roteador.processar_turno(
            pedido=PedidoAula(
                materia_id=mat.id,
                modulo_id=mod.id,
                mensagem="Explique passo a passo busca binaria",
            ),
            materia=mat,
            modulo=mod,
        )
        assert resp.provedor_usado == "ollama"
        assert resp.modelo_usado == "gemma3:12b"
        assert "Fallback" in resp.observacao_sistema
        assert resp.lousa.titulo == "Teste"

    # Simula ambos offline -> fallback determinístico Biblioteca Offline
    with (
        patch.object(toca.fitas_nuvem["gemini"], "gerar", new=AsyncMock(side_effect=RuntimeError("Offline"))),
        patch.object(toca.fita_local, "gerar", new=AsyncMock(side_effect=RuntimeError("Ollama fechado"))),
        patch.object(toca.fita_local, "gerar_embedding", new=AsyncMock(return_value=None)),
    ):
        resp_off = await roteador.processar_turno(
            pedido=PedidoAula(
                materia_id=mat.id,
                modulo_id=mod.id,
                mensagem="Explique notacao Big-O",
            ),
            materia=mat,
            modulo=mod,
        )
        assert resp_off.provedor_usado in {"biblioteca_offline", "tutor_ancorado"}
        assert len(resp_off.fontes) >= 1


def test_endpoints_fastapi_completos(tmp_path: Path) -> None:
    app = criar_app(
        biblioteca_db_path=tmp_path / "api_bib.db",
        sessoes_db_path=tmp_path / "api_sessoes.db",
        config_json_path=tmp_path / "api_cfg.json",
        pasta_zim=tmp_path / "api_kiwix",
    )

    with TestClient(app) as client:
        # Mocka chamadas de rede para testes rápidos e determinísticos
        ctx = app.state.ctx
        with (
            patch.object(ctx.toca_fitas.fita_local, "listar_modelos", new=AsyncMock(return_value=[])),
            patch.object(ctx.toca_fitas.fita_local, "gerar_embedding", new=AsyncMock(return_value=None)),
            patch.object(ctx.biblioteca.plugin_kiwix, "verificar_servidor", new=AsyncMock(return_value=False)),
            patch.object(ctx.biblioteca.plugin_kiwix, "buscar", new=AsyncMock(return_value=[])),
            patch.object(ctx.biblioteca.plugin_wikipedia, "buscar", new=AsyncMock(return_value=[])),
            patch.object(ctx.biblioteca.plugin_github, "buscar", new=AsyncMock(return_value=[])),
        ):
            r_saude = client.get("/api/saude")
            assert r_saude.status_code == 200
            assert r_saude.json()["total_materias"] == 3

            r_mats = client.get("/api/materias")
            assert r_mats.status_code == 200
            assert len(r_mats.json()["materias"]) == 3

            r_sim_mlp = client.get("/api/materias/modelos_linguagem_3/simulado")
            assert r_sim_mlp.status_code == 200
            dados_sim_mlp = r_sim_mlp.json()
            assert dados_sim_mlp["total_questoes"] == 20
            assert all(len(q["alternativas"]) == 5 for q in dados_sim_mlp["questoes"])

            r_sim = client.get("/api/materias/estruturas_de_dados_1/simulado")
            assert r_sim.status_code == 200
            dados_sim = r_sim.json()
            assert dados_sim["total_questoes"] == 20
            assert all(len(q["alternativas"]) == 5 for q in dados_sim["questoes"])

            r_sim_rc = client.get("/api/materias/redes_de_computadores_1/simulado")
            assert r_sim_rc.status_code == 200
            dados_sim_rc = r_sim_rc.json()
            assert dados_sim_rc["total_questoes"] == 20
            assert all(len(q["alternativas"]) == 5 for q in dados_sim_rc["questoes"])

            r_mod = client.get("/api/materias/estruturas_de_dados_1/modulos/m01_ponteiros_memoria")
            assert r_mod.status_code == 200
            assert r_mod.json()["quadro_inicial"]["diagrama_mermaid"]
            assert r_mod.json()["quadro_inicial"]["linguagem_codigo"] == "c"

            r_perg = client.post(
                "/api/aula/perguntar",
                json={
                    "materia_id": "estruturas_de_dados_1",
                    "modulo_id": "m01_ponteiros_memoria",
                    "mensagem": "Como funciona ponteiro e passagem por referencia em C?",
                },
            )
            assert r_perg.status_code == 200
            dados_perg = r_perg.json()
            assert dados_perg["resposta"]["lousa"]["titulo"]
            assert len(dados_perg["resposta"]["fontes"]) >= 1

            r_quiz = client.post(
                "/api/aula/quiz/responder",
                json={
                    "materia_id": "estruturas_de_dados_1",
                    "modulo_id": "m01_ponteiros_memoria",
                    "acertou": True,
                },
            )
            assert r_quiz.status_code == 200
            assert r_quiz.json()["expressao_professor"] == "celebrando"
            assert r_quiz.json()["progresso"]["quizzes_acertos"] == 1

            r_hist = client.get("/api/aula/historico/estruturas_de_dados_1")
            assert r_hist.status_code == 200
            assert len(r_hist.json()["mensagens"]) == 2
            assert len(r_hist.json()["quadros"]) == 1

            r_bib = client.get("/api/biblioteca/buscar?q=pilha&materia_id=estruturas_de_dados_1&online=false")
            assert r_bib.status_code == 200
            assert len(r_bib.json()["resultados"]) >= 1

            r_cfg_get = client.get("/api/cerebro/config")
            assert r_cfg_get.status_code == 200

            r_cfg_post = client.post(
                "/api/cerebro/config",
                json={"brain_mode": "local", "cloud_tape": "groq"},
            )
            assert r_cfg_post.status_code == 200
            assert r_cfg_post.json()["config"]["brain_mode"] == "local"
            assert r_cfg_post.json()["config"]["cloud_tape"] == "groq"

            r_del = client.delete("/api/aula/historico/estruturas_de_dados_1")
            assert r_del.status_code == 200
            assert client.get("/api/aula/historico/estruturas_de_dados_1").json()["mensagens"] == []

