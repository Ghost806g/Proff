import { useCallback, useEffect, useState } from "react";
import {
  AlertCircle,
  Award,
  BookOpen,
  Code2,
  Disc3,
  FileDown,
  GraduationCap,
  Layers,
  Maximize2,
  Minimize2,
  Network,
  PanelLeftClose,
  PanelLeftOpen,
  PanelRightClose,
  PanelRightOpen,
  RotateCcw,
} from "lucide-react";

import { AvatarProfessor } from "./components/AvatarProfessor";
import { BarraLateralMaterias } from "./components/BarraLateralMaterias";
import { ChatSalaDeAula } from "./components/ChatSalaDeAula";
import { LousaInterativa, type AbaLousa } from "./components/LousaInterativa";
import { ModalExportarPDF } from "./components/ModalExportarPDF";
import { PainelBiblioteca } from "./components/PainelBiblioteca";
import { PainelTocaFitas } from "./components/PainelTocaFitas";
import { api } from "./services/api";
import type {
  AcaoRapidaPedagogica,
  ConfigPayloadCompleto,
  EstadoAvatar,
  LousaConteudo,
  Materia,
  MensagemSala,
  ModuloMateria,
} from "./types/professor";

export default function App() {
  const [materias, setMaterias] = useState<Materia[]>([]);
  const [materiaAtiva, setMateriaAtiva] = useState<Materia | null>(null);
  const [moduloAtivo, setModuloAtivo] = useState<ModuloMateria | null>(null);

  const [mensagens, setMensagens] = useState<MensagemSala[]>([]);
  const [quadros, setQuadros] = useState<LousaConteudo[]>([]);
  const [indiceQuadro, setIndiceQuadro] = useState<number>(0);
  const [abaForcadaLousa, setAbaForcadaLousa] = useState<AbaLousa | null>(null);

  const [expressao, setExpressao] = useState<EstadoAvatar>("ouvindo");
  const [provedorUsado, setProvedorUsado] = useState<string>("modulo_local");
  const [modeloUsado, setModeloUsado] = useState<string>("");

  const [carregandoInicial, setCarregandoInicial] = useState(true);
  const [enviando, setEnviando] = useState(false);
  const [erroConexao, setErroConexao] = useState("");

  const [configCerebro, setConfigCerebro] = useState<ConfigPayloadCompleto | null>(
    null
  );
  const [tocaFitasAberto, setTocaFitasAberto] = useState(false);
  const [bibliotecaAberta, setBibliotecaAberta] = useState(false);
  const [exportarPDFAberto, setExportarPDFAberto] = useState(false);
  const [mostrarTrilha, setMostrarTrilha] = useState(true);
  const [mostrarChat, setMostrarChat] = useState(true);

  const carregarContextoMateria = useCallback(
    async (materia: Materia, moduloPreferido?: ModuloMateria) => {
      const mod = moduloPreferido || materia.modulos[0] || null;
      setModuloAtivo(mod);
      const idsModulosValidos = new Set(materia.modulos.map((m) => m.id));

      try {
        const hist = await api.obterHistorico(materia.id);
        setMensagens(hist.mensagens);
        setMateriaAtiva({ ...materia, progresso: hist.progresso });
        setMaterias((prev) =>
          prev.map((m) =>
            m.id === materia.id ? { ...m, progresso: hist.progresso } : m
          )
        );

        const quadrosValidos = hist.quadros.filter(
          (q) => !q.modulo_id || idsModulosValidos.has(q.modulo_id)
        );

        if (quadrosValidos.length > 0 && !moduloPreferido) {
          const listaQuadros = quadrosValidos.map((q) => q.lousa);
          setQuadros(listaQuadros);
          setIndiceQuadro(listaQuadros.length - 1);
          const ultimaAssistente = [...hist.mensagens]
            .reverse()
            .find((m) => m.role === "assistant");
          setExpressao(ultimaAssistente?.expressao || "explicando");
          setProvedorUsado(ultimaAssistente?.provedor || "modulo_local");
          setModeloUsado(ultimaAssistente?.modelo || "");
          return;
        }
      } catch {
        // segue para abrir módulo inicial
      }

      if (mod) {
        try {
          const dadosMod = await api.abrirModulo(materia.id, mod.id);
          setQuadros([dadosMod.quadro_inicial]);
          setIndiceQuadro(0);
          setExpressao("ouvindo");
          setProvedorUsado("modulo_local");
          setModeloUsado(materia.codigo);
          setMateriaAtiva((prev) =>
            prev ? { ...prev, progresso: dadosMod.progresso } : prev
          );
        } catch {
          setQuadros([]);
        }
      } else {
        setQuadros([]);
      }
    },
    []
  );

  useEffect(() => {
    let cancelado = false;

    async function inicializar() {
      setCarregandoInicial(true);
      setErroConexao("");
      try {
        const [listaMaterias, cfg] = await Promise.all([
          api.listarMaterias(),
          api.obterConfigCerebro(),
        ]);
        if (cancelado) return;
        setMaterias(listaMaterias);
        setConfigCerebro(cfg);
        if (listaMaterias.length > 0) {
          setMateriaAtiva(listaMaterias[0]);
          await carregarContextoMateria(listaMaterias[0]);
        }
      } catch (err) {
        if (!cancelado) {
          setErroConexao(
            err instanceof Error
              ? err.message
              : "Não foi possível conectar ao backend FastAPI em 127.0.0.1:8000."
          );
        }
      } finally {
        if (!cancelado) setCarregandoInicial(false);
      }
    }

    void inicializar();
    return () => {
      cancelado = true;
    };
  }, [carregarContextoMateria]);

  const selecionarMateria = async (mat: Materia) => {
    setMateriaAtiva(mat);
    setAbaForcadaLousa("slides");
    await carregarContextoMateria(mat);
  };

  const selecionarModulo = async (mod: ModuloMateria) => {
    if (!materiaAtiva) return;
    setModuloAtivo(mod);
    setAbaForcadaLousa("slides");
    try {
      const dadosMod = await api.abrirModulo(materiaAtiva.id, mod.id);
      setQuadros((prev) => {
        const proximos = [...prev, dadosMod.quadro_inicial];
        setIndiceQuadro(proximos.length - 1);
        return proximos;
      });
      setExpressao("escrevendo");
      setProvedorUsado("modulo_local");
      setModeloUsado(materiaAtiva.codigo);
      setMateriaAtiva((prev) =>
        prev ? { ...prev, progresso: dadosMod.progresso } : prev
      );
      setMaterias((prev) =>
        prev.map((m) =>
          m.id === materiaAtiva.id ? { ...m, progresso: dadosMod.progresso } : m
        )
      );
    } catch {
      // mantém estado atual
    }
  };

  const enviarPergunta = async (
    texto: string,
    acaoRapida?: AcaoRapidaPedagogica,
    moduloOverride?: ModuloMateria
  ) => {
    if (!materiaAtiva || enviando) return;
    const modAlvo = moduloOverride || moduloAtivo;

    const msgAlunoTemp: MensagemSala = {
      id: Date.now(),
      role: "user",
      content: texto,
      modulo_id: modAlvo?.id,
    };
    setMensagens((prev) => [...prev, msgAlunoTemp]);
    setEnviando(true);
    setExpressao("pesquisando");

    try {
      const { resposta, progresso } = await api.perguntar({
        materia_id: materiaAtiva.id,
        modulo_id: modAlvo?.id,
        mensagem: texto,
        acao_rapida: acaoRapida,
      });

      const msgProfessor: MensagemSala = {
        id: Date.now() + 1,
        role: "assistant",
        content: resposta.fala,
        modulo_id: modAlvo?.id,
        expressao: resposta.expressao,
        provedor: resposta.provedor_usado,
        modelo: resposta.modelo_usado,
        fontes: resposta.fontes,
        sugestoes: resposta.sugestoes_proximos_passos,
        observacao_sistema: resposta.observacao_sistema,
      };

      setMensagens((prev) => [...prev, msgProfessor]);
      setQuadros((prev) => {
        const proximos = [...prev, resposta.lousa];
        setIndiceQuadro(proximos.length - 1);
        return proximos;
      });
      setExpressao(resposta.expressao);
      setProvedorUsado(resposta.provedor_usado);
      setModeloUsado(resposta.modelo_usado);
      setMateriaAtiva((prev) => (prev ? { ...prev, progresso } : prev));
      setMaterias((prev) =>
        prev.map((m) => (m.id === materiaAtiva.id ? { ...m, progresso } : m))
      );
    } catch (err) {
      const msgErro: MensagemSala = {
        id: Date.now() + 2,
        role: "assistant",
        content:
          err instanceof Error
            ? `Ops, houve um erro ao consultar o Cérebro: ${err.message}`
            : "Erro inesperado ao falar com o professor.",
        expressao: "incentivando",
      };
      setMensagens((prev) => [...prev, msgErro]);
      setExpressao("incentivando");
    } finally {
      setEnviando(false);
    }
  };

  const iniciarAulaModulo = async (mod: ModuloMateria) => {
    setModuloAtivo(mod);
    const ehRedes = materiaAtiva?.id === "redes_de_computadores_1";
    const ehCSharp = materiaAtiva?.id === "modelos_linguagem_3";
    await enviarPergunta(
      ehRedes
        ? `Professor, explique passo a passo os conceitos principais, fórmulas e exemplos práticos de "${mod.titulo}" citando os slides.`
        : ehCSharp
        ? `Professor, explique passo a passo os conceitos principais e o código em C# (.NET) de "${mod.titulo}" citando os slides.`
        : `Professor, explique passo a passo os conceitos principais e o código em C de "${mod.titulo}" citando os slides.`,
      undefined,
      mod
    );
  };

  const responderQuiz = async (acertou: boolean) => {
    if (!materiaAtiva) return;
    try {
      const res = await api.registrarQuiz({
        materia_id: materiaAtiva.id,
        modulo_id: moduloAtivo?.id,
        acertou,
      });
      setExpressao(res.expressao_professor);
      setMateriaAtiva((prev) =>
        prev ? { ...prev, progresso: res.progresso } : prev
      );
      setMaterias((prev) =>
        prev.map((m) =>
          m.id === materiaAtiva.id ? { ...m, progresso: res.progresso } : m
        )
      );
    } catch {
      setExpressao(acertou ? "celebrando" : "incentivando");
    }
  };

  const limparAula = async () => {
    if (!materiaAtiva) return;
    try {
      await api.limparHistorico(materiaAtiva.id);
      await carregarContextoMateria(materiaAtiva, moduloAtivo || undefined);
    } catch {
      // ignora
    }
  };

  const lousaAtual = quadros[indiceQuadro] || null;
  const statusFitas = configCerebro?.status_toca_fitas;
  const labelModo =
    statusFitas?.modo === "local"
      ? "Só Local (Ollama)"
      : statusFitas?.modo === "cloud"
      ? `Nuvem (${statusFitas.fita_nuvem_ativa})`
      : `Híbrido · Ollama + ${statusFitas?.fita_nuvem_ativa || "gemini"}`;

  const modoFocoLousa = !mostrarTrilha && !mostrarChat;
  const alternarFocoLousa = () => {
    if (modoFocoLousa) {
      setMostrarTrilha(true);
      setMostrarChat(true);
    } else {
      setMostrarTrilha(false);
      setMostrarChat(false);
    }
  };

  const classeColunaLousa =
    mostrarTrilha && mostrarChat
      ? "lg:col-span-6"
      : mostrarTrilha && !mostrarChat
      ? "lg:col-span-9"
      : !mostrarTrilha && mostrarChat
      ? "lg:col-span-8"
      : "lg:col-span-12";

  const classeColunaChat =
    mostrarTrilha && mostrarChat ? "lg:col-span-3" : "lg:col-span-4";

  return (
    <div className="flex min-h-screen flex-col bg-slate-950 text-slate-100 lg:h-screen lg:overflow-hidden">
      {/* Barra Superior com Seletor de Disciplinas Integrado */}
      <header className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-800 bg-slate-900/95 px-4 py-2.5 backdrop-blur">
        <div className="flex flex-wrap items-center gap-3">
          <div className="flex items-center gap-2.5">
            <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-emerald-500 text-slate-950 shadow-sm">
              <GraduationCap className="h-5 w-5" />
            </div>
            <div>
              <h1 className="text-sm font-bold tracking-tight text-slate-100 sm:text-base">
                ProjetoProfessor
              </h1>
              <p className="text-[11px] text-slate-400">
                Plataforma Acadêmica Interativa
              </p>
            </div>
          </div>

          {/* Seletor Moderno de Disciplinas na Barra Superior */}
          <div className="flex flex-wrap items-center gap-1.5 rounded-xl border border-slate-800 bg-slate-950/90 p-1">
            {materias.map((mat) => {
              const ativa = mat.id === materiaAtiva?.id;
              const Icone =
                mat.icone === "network"
                  ? Network
                  : mat.icone === "code"
                  ? Code2
                  : Layers;
              return (
                <button
                  key={mat.id}
                  type="button"
                  onClick={() => void selecionarMateria(mat)}
                  className={`inline-flex items-center gap-2 rounded-lg px-3 py-1.5 text-xs font-bold transition ${
                    ativa
                      ? "bg-emerald-500 text-slate-950 shadow-sm"
                      : "text-slate-300 hover:bg-slate-800 hover:text-white"
                  }`}
                >
                  <Icone className="h-3.5 w-3.5" />
                  <span>{mat.codigo}</span>
                  <span className="hidden md:inline">· {mat.nome}</span>
                </button>
              );
            })}
          </div>
        </div>

        {/* Controles Direitos: PDF + Simulado 20 Questões + Layout + Toca-Fitas + Biblioteca */}
        <div className="flex flex-wrap items-center gap-2">
          <button
            type="button"
            onClick={() => setExportarPDFAberto(true)}
            className="inline-flex items-center gap-1.5 rounded-xl border border-emerald-400/50 bg-emerald-500/20 px-3 py-1.5 text-xs font-bold text-emerald-100 shadow-sm transition hover:bg-emerald-500/30"
          >
            <FileDown className="h-4 w-4 text-emerald-300" />
            Transformar em PDF
          </button>

          <button
            type="button"
            onClick={() => setAbaForcadaLousa("simulado")}
            className="inline-flex items-center gap-1.5 rounded-xl bg-violet-500 px-3 py-1.5 text-xs font-bold text-slate-950 shadow-sm transition hover:bg-violet-400"
          >
            <Award className="h-4 w-4" />
            Simulado 20 Questões (A–E)
          </button>

          <div className="flex items-center gap-1 rounded-xl border border-slate-800 bg-slate-950/70 p-1">
            <button
              type="button"
              onClick={() => setMostrarTrilha((v) => !v)}
              className={`inline-flex items-center gap-1 rounded-lg px-2 py-1 text-xs font-medium transition ${
                mostrarTrilha
                  ? "bg-slate-800 text-slate-200 hover:text-emerald-200"
                  : "text-slate-400 hover:bg-slate-900 hover:text-slate-200"
              }`}
              title={mostrarTrilha ? "Esconder Roteiro de Aulas" : "Mostrar Roteiro de Aulas"}
            >
              {mostrarTrilha ? <PanelLeftClose className="h-3.5 w-3.5" /> : <PanelLeftOpen className="h-3.5 w-3.5" />}
              <span className="hidden xl:inline">Módulos</span>
            </button>

            <button
              type="button"
              onClick={alternarFocoLousa}
              className={`inline-flex items-center gap-1 rounded-lg px-2.5 py-1 text-xs font-semibold transition ${
                modoFocoLousa
                  ? "bg-amber-500/20 text-amber-200 ring-1 ring-amber-400/40"
                  : "text-emerald-300 hover:bg-emerald-500/15"
              }`}
              title="Modo Foco: esconder ou mostrar as duas laterais para ampliar o quadro"
            >
              {modoFocoLousa ? <Minimize2 className="h-3.5 w-3.5" /> : <Maximize2 className="h-3.5 w-3.5" />}
              <span>{modoFocoLousa ? "Sair do Foco" : "Foco na Lousa"}</span>
            </button>

            <button
              type="button"
              onClick={() => setMostrarChat((v) => !v)}
              className={`inline-flex items-center gap-1 rounded-lg px-2 py-1 text-xs font-medium transition ${
                mostrarChat
                  ? "bg-slate-800 text-slate-200 hover:text-emerald-200"
                  : "text-slate-400 hover:bg-slate-900 hover:text-slate-200"
              }`}
              title={mostrarChat ? "Esconder Tira-Dúvidas" : "Mostrar Tira-Dúvidas"}
            >
              {mostrarChat ? <PanelRightClose className="h-3.5 w-3.5" /> : <PanelRightOpen className="h-3.5 w-3.5" />}
              <span className="hidden xl:inline">Chat</span>
            </button>
          </div>

          <button
            type="button"
            onClick={() => setTocaFitasAberto(true)}
            className="inline-flex items-center gap-2 rounded-xl border border-slate-700 bg-slate-950/80 px-3 py-1.5 text-xs font-medium text-slate-200 transition hover:border-emerald-500/50 hover:text-emerald-200"
          >
            <Disc3 className="h-4 w-4 text-emerald-400" />
            <span className="hidden sm:inline">{labelModo}</span>
            <span
              className={`h-2 w-2 rounded-full ${
                statusFitas?.deck_local.online ? "bg-emerald-400" : "bg-amber-400"
              }`}
            />
          </button>

          <button
            type="button"
            onClick={() => setBibliotecaAberta(true)}
            className="inline-flex items-center gap-1.5 rounded-xl border border-slate-700 bg-slate-950/80 px-2.5 py-1.5 text-xs font-medium text-slate-200 transition hover:border-cyan-500/50 hover:text-cyan-200"
          >
            <BookOpen className="h-4 w-4 text-cyan-400" />
            <span className="hidden sm:inline">Biblioteca</span>
          </button>

          {materiaAtiva && (
            <button
              type="button"
              onClick={limparAula}
              className="inline-flex items-center gap-1 rounded-xl border border-slate-800 bg-slate-950/60 px-2.5 py-1.5 text-xs text-slate-400 hover:border-slate-700 hover:text-slate-200"
              title="Reiniciar histórico da disciplina"
            >
              <RotateCcw className="h-3.5 w-3.5" />
            </button>
          )}
        </div>
      </header>

      {/* Banner de erro de conexão com o backend */}
      {erroConexao && (
        <div className="mx-4 mt-3 flex items-center gap-2.5 rounded-xl border border-rose-500/40 bg-rose-950/40 px-4 py-3 text-xs text-rose-200">
          <AlertCircle className="h-4 w-4 shrink-0 text-rose-400" />
          <span>
            {erroConexao} Verifique se o backend está rodando em{" "}
            <code className="rounded bg-slate-900 px-1.5 py-0.5 text-rose-100">
              uvicorn Cerebro.api:app --port 8000
            </code>
            .
          </span>
        </div>
      )}

      {/* Área Principal da Sala de Aula (Colunas Dinâmicas com Laterais Retráteis) */}
      <main className="grid min-h-0 flex-1 grid-cols-1 gap-3 p-3 lg:grid-cols-12">
        {/* Coluna 1: Roteiro de Módulos (Retrátil) */}
        {mostrarTrilha && (
          <div className="min-h-[300px] lg:col-span-3 lg:min-h-0">
            {carregandoInicial ? (
              <div className="flex h-full items-center justify-center rounded-2xl border border-slate-800 bg-slate-900/60 p-6 text-xs text-slate-400">
                Carregando roteiro...
              </div>
            ) : (
              <BarraLateralMaterias
                materiaAtiva={materiaAtiva}
                moduloAtivo={moduloAtivo}
                onSelecionarModulo={selecionarModulo}
                onIniciarAulaModulo={iniciarAulaModulo}
                onAbrirSimulado={() => setAbaForcadaLousa("simulado")}
              />
            )}
          </div>
        )}

        {/* Coluna 2: Professor + Título no Topo e Lousa com Slide em Tela Cheia */}
        <div className={`flex min-h-[540px] flex-col gap-2 lg:min-h-0 ${classeColunaLousa}`}>
          <AvatarProfessor
            expressao={expressao}
            carregando={enviando}
            provedorUsado={provedorUsado}
            modeloUsado={modeloUsado}
            tituloAula={lousaAtual?.titulo || moduloAtivo?.titulo}
            subtituloMateria={materiaAtiva?.nome}
            ehRedes={materiaAtiva?.id === "redes_de_computadores_1"}
            mostrarTrilha={mostrarTrilha}
            mostrarChat={mostrarChat}
            onAlternarTrilha={() => setMostrarTrilha((v) => !v)}
            onAlternarChat={() => setMostrarChat((v) => !v)}
            onAlternarFoco={alternarFocoLousa}
            onAbrirExportarPDF={() => setExportarPDFAberto(true)}
          />
          <LousaInterativa
            lousa={lousaAtual}
            materiaId={materiaAtiva?.id || "estruturas_de_dados_1"}
            moduloId={moduloAtivo?.id}
            abaForcada={abaForcadaLousa}
            onLimparAbaForcada={() => setAbaForcadaLousa(null)}
            indiceAtual={indiceQuadro}
            totalQuadros={quadros.length}
            onMudarQuadro={setIndiceQuadro}
            onResponderQuiz={responderQuiz}
            onAbrirExportarPDF={() => setExportarPDFAberto(true)}
            onPerguntarAoProfessor={(pergunta) => {
              setMostrarChat(true);
              void enviarPergunta(pergunta);
            }}
          />
        </div>

        {/* Coluna 3: Chat e Fontes (Retrátil) */}
        {mostrarChat && (
          <div className={`min-h-[420px] lg:min-h-0 ${classeColunaChat}`}>
            <ChatSalaDeAula
              mensagens={mensagens}
              enviando={enviando}
              materiaId={materiaAtiva?.id}
              moduloTitulo={moduloAtivo?.titulo}
              onEnviar={(texto, acao) => void enviarPergunta(texto, acao)}
            />
          </div>
        )}
      </main>

      {/* Modais */}
      <ModalExportarPDF
        aberto={exportarPDFAberto}
        onFechar={() => setExportarPDFAberto(false)}
        materiaAtiva={materiaAtiva}
        moduloAtivo={moduloAtivo}
        lousaAtual={lousaAtual}
      />

      <PainelTocaFitas
        aberto={tocaFitasAberto}
        estadoInicial={configCerebro}
        onFechar={() => setTocaFitasAberto(false)}
        onAtualizado={(novo) => setConfigCerebro(novo)}
      />

      <PainelBiblioteca
        aberto={bibliotecaAberta}
        materiaAtiva={materiaAtiva}
        onFechar={() => setBibliotecaAberta(false)}
      />
    </div>
  );
}
