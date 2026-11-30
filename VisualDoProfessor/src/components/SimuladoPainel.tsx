import { useEffect, useMemo, useState } from "react";
import ReactMarkdown from "react-markdown";
import rehypeKatex from "rehype-katex";
import remarkGfm from "remark-gfm";
import remarkMath from "remark-math";
import {
  Award,
  BarChart3,
  Check,
  CheckCircle2,
  ChevronLeft,
  ChevronRight,
  Clock,
  Code2,
  Copy,
  Filter,
  Flag,
  Loader2,
  MessageSquarePlus,
  Play,
  RotateCcw,
  Save,
  Sparkles,
  Terminal,
  Trophy,
  XCircle,
} from "lucide-react";

import { api } from "../services/api";
import type {
  HistoricoSimuladoItem,
  QuestaoSimulado,
  ResultadoExecucaoCodigo,
} from "../types/professor";

interface SimuladoPainelProps {
  materiaId: string;
  onRegistrarResposta: (acertou: boolean) => void;
  onPerguntarAoProfessor?: (pergunta: string) => void;
}

const LETRAS = ["A", "B", "C", "D", "E"];

function formatarTempo(segundos: number): string {
  const s = Math.max(0, Math.floor(segundos));
  const min = Math.floor(s / 60);
  const seg = s % 60;
  return `${String(min).padStart(2, "0")}:${String(seg).padStart(2, "0")}`;
}

export function SimuladoPainel({
  materiaId,
  onRegistrarResposta,
  onPerguntarAoProfessor,
}: SimuladoPainelProps) {
  const [questoes, setQuestoes] = useState<QuestaoSimulado[]>([]);
  const [titulo, setTitulo] = useState("Simulado Oficial (20 Questões A–E)");
  const [carregando, setCarregando] = useState(true);
  const [temaFiltro, setTemaFiltro] = useState<string>("TODOS");
  const [indiceAtual, setIndiceAtual] = useState(0);
  const [respostas, setRespostas] = useState<Record<string, number>>({});
  const [copiado, setCopiado] = useState(false);

  // Modo Treino vs Modo Prova Oficial Cronometrada
  const [modoSimulado, setModoSimulado] = useState<"treino" | "prova">("treino");
  const [provaFinalizada, setProvaFinalizada] = useState(false);
  const [tempoSegundos, setTempoSegundos] = useState(0);

  // Histórico SQLite de Simulados
  const [historico, setHistorico] = useState<HistoricoSimuladoItem[]>([]);
  const [mostrarHistorico, setMostrarHistorico] = useState(false);
  const [salvandoNota, setSalvandoNota] = useState(false);
  const [notaSalvaAtual, setNotaSalvaAtual] = useState(false);

  // Executor de código inline por questão
  const [executandoQuestaoId, setExecutandoQuestaoId] = useState<string | null>(
    null
  );
  const [resultadosCodigo, setResultadosCodigo] = useState<
    Record<string, ResultadoExecucaoCodigo>
  >({});

  const ehCSharp = materiaId === "modelos_linguagem_3";
  const ehRedes = materiaId === "redes_de_computadores_1";
  const linguagemExecucao = ehCSharp ? "csharp" : ehRedes ? "python" : "c";
  const labelCodigoQuestao = ehCSharp
    ? "Trecho de Código em C# (.NET) da Questão"
    : ehRedes
    ? "Cenário Técnico / Cálculo / Topologia da Questão"
    : "Trecho de Código em Linguagem C da Questão";

  useEffect(() => {
    let cancelado = false;
    setCarregando(true);
    Promise.all([
      api.obterSimulado(materiaId),
      api.obterHistoricoSimulados(materiaId).catch(() => []),
    ])
      .then(([dados, hist]) => {
        if (cancelado) return;
        setQuestoes(dados.questoes);
        setTitulo(dados.titulo);
        setHistorico(hist);
        setTemaFiltro("TODOS");
        setIndiceAtual(0);
        setRespostas({});
        setProvaFinalizada(false);
        setTempoSegundos(0);
        setNotaSalvaAtual(false);
        setResultadosCodigo({});
      })
      .catch(() => {
        if (!cancelado) setQuestoes([]);
      })
      .finally(() => {
        if (!cancelado) setCarregando(false);
      });

    return () => {
      cancelado = true;
    };
  }, [materiaId]);

  // Cronômetro ativo durante o simulado (para antes da entrega no Modo Prova ou enquanto responde no Treino)
  useEffect(() => {
    if (carregando || provaFinalizada) return;
    const timer = window.setInterval(() => {
      setTempoSegundos((t) => t + 1);
    }, 1000);
    return () => window.clearInterval(timer);
  }, [carregando, provaFinalizada, modoSimulado]);

  const temasDisponiveis = useMemo(() => {
    const s = new Set<string>();
    questoes.forEach((q) => s.add(q.tema));
    return ["TODOS", ...Array.from(s)];
  }, [questoes]);

  const questoesFiltradas = useMemo(() => {
    if (temaFiltro === "TODOS") return questoes;
    return questoes.filter((q) => q.tema === temaFiltro);
  }, [questoes, temaFiltro]);

  const questaoAtual =
    questoesFiltradas[indiceAtual] || questoesFiltradas[0] || null;

  const totalRespondidas = Object.keys(respostas).length;
  const totalAcertos = questoes.reduce((acc, q) => {
    const resp = respostas[q.id];
    return resp !== undefined && resp === q.correta_indice ? acc + 1 : acc;
  }, 0);

  const divisorPercentual =
    modoSimulado === "prova"
      ? Math.max(1, questoes.length)
      : Math.max(1, totalRespondidas);
  const percentual =
    totalRespondidas > 0
      ? Math.round((totalAcertos / divisorPercentual) * 100)
      : 0;
  const nota10 =
    questoes.length > 0
      ? ((totalAcertos / questoes.length) * 10).toFixed(1)
      : "0.0";

  const temasParaRevisar = useMemo(() => {
    const errados = new Set<string>();
    questoes.forEach((q) => {
      const resp = respostas[q.id];
      if (resp === undefined || resp !== q.correta_indice) {
        errados.add(q.tema);
      }
    });
    return Array.from(errados);
  }, [questoes, respostas]);

  if (carregando) {
    return (
      <div className="flex h-64 items-center justify-center rounded-2xl border border-slate-800 bg-slate-950/60 p-6 text-sm text-slate-300">
        Carregando banco de 20 questões comentadas (A a E)...
      </div>
    );
  }

  if (!questaoAtual) {
    return (
      <div className="rounded-2xl border border-slate-800 bg-slate-950/60 p-6 text-center text-sm text-slate-400">
        Nenhuma questão disponível para este filtro.
      </div>
    );
  }

  const escolhaAtual = respostas[questaoAtual.id];
  const jaRespondeu = escolhaAtual !== undefined;
  // No Modo Treino, o gabarito aparece imediatamente ao clicar; no Modo Prova, só após entregar a prova
  const exibirGabarito =
    modoSimulado === "treino" ? jaRespondeu : provaFinalizada;

  const selecionarAlternativa = (idx: number) => {
    if (modoSimulado === "treino" && jaRespondeu) return;
    if (modoSimulado === "prova" && provaFinalizada) return;

    setRespostas((prev) => ({ ...prev, [questaoAtual.id]: idx }));
    setNotaSalvaAtual(false);
    if (modoSimulado === "treino") {
      onRegistrarResposta(idx === questaoAtual.correta_indice);
    }
  };

  const reiniciarSimulado = (novoModo?: "treino" | "prova") => {
    if (novoModo) setModoSimulado(novoModo);
    setRespostas({});
    setIndiceAtual(0);
    setProvaFinalizada(false);
    setTempoSegundos(0);
    setNotaSalvaAtual(false);
  };

  const registrarResultadoNoBanco = async (modoRegistro: "treino" | "prova") => {
    if (salvandoNota) return;
    setSalvandoNota(true);
    try {
      const res = await api.salvarResultadoSimulado(materiaId, {
        modo: modoRegistro,
        acertos: totalAcertos,
        total_questoes: questoes.length || 20,
        tempo_segundos: tempoSegundos,
        temas_revisar: temasParaRevisar.slice(0, 6),
      });
      setHistorico(res.historico);
      setNotaSalvaAtual(true);
    } catch {
      // ignora erro silencioso
    } finally {
      setSalvandoNota(false);
    }
  };

  const finalizarProvaOficial = async () => {
    setProvaFinalizada(true);
    onRegistrarResposta(totalAcertos >= Math.ceil(questoes.length * 0.6));
    await registrarResultadoNoBanco("prova");
  };

  const copiarCodigoQuestao = async (texto: string) => {
    if (!texto) return;
    try {
      await navigator.clipboard.writeText(texto);
      setCopiado(true);
      setTimeout(() => setCopiado(false), 1800);
    } catch {
      // ignora
    }
  };

  const executarCodigoDaQuestao = async (q: QuestaoSimulado) => {
    if (!q.codigo_c || executandoQuestaoId === q.id) return;
    setExecutandoQuestaoId(q.id);
    try {
      const res = await api.executarCodigo({
        codigo: q.codigo_c,
        linguagem: linguagemExecucao,
      });
      setResultadosCodigo((prev) => ({ ...prev, [q.id]: res }));
    } catch (err) {
      setResultadosCodigo((prev) => ({
        ...prev,
        [q.id]: {
          sucesso: false,
          linguagem: linguagemExecucao.toUpperCase(),
          compilador: "erro",
          stdout: "",
          stderr:
            err instanceof Error
              ? err.message
              : "Falha ao executar código da questão.",
          codigo_saida: -1,
          tempo_ms: 0,
        },
      }));
    } finally {
      setExecutandoQuestaoId(null);
    }
  };

  const perguntarQuestaoAoProfessor = (q: QuestaoSimulado) => {
    if (!onPerguntarAoProfessor) return;
    const letraMarcada =
      respostas[q.id] !== undefined ? LETRAS[respostas[q.id]] : "nenhuma ainda";
    const letraGabarito = LETRAS[q.correta_indice];
    const prompt = [
      `Prof. Atlas, me explique passo a passo a **Questão ${q.numero}** do Simulado sobre **${q.tema}**:`,
      `> ${q.enunciado}`,
      q.codigo_c ? `\nCódigo/Cenário da questão:\n\`\`\`\n${q.codigo_c}\n\`\`\`` : "",
      `\nMarquei a alternativa **(${letraMarcada})** e o gabarito oficial é **(${letraGabarito}) - ${q.alternativas[q.correta_indice]}**. Por que essa é a resposta correta?`,
    ]
      .filter(Boolean)
      .join("\n");
    onPerguntarAoProfessor(prompt);
  };

  const resultadoExecAtual = resultadosCodigo[questaoAtual.id];

  return (
    <div className="space-y-4">
      {/* Cabeçalho do Simulado + Seletor Modo Treino vs Modo Prova Oficial */}
      <div className="rounded-2xl border border-emerald-500/30 bg-slate-950/90 p-4 shadow-lg">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <div className="flex flex-wrap items-center gap-2">
              <Award className="h-5 w-5 text-amber-400" />
              <h3 className="text-base font-bold text-slate-100">{titulo}</h3>
              <span className="inline-flex items-center gap-1 rounded-lg border border-sky-500/30 bg-sky-500/10 px-2.5 py-0.5 font-mono text-xs font-bold text-sky-300">
                <Clock className="h-3.5 w-3.5" />
                {formatarTempo(tempoSegundos)}
              </span>
            </div>
            <p className="mt-0.5 text-xs text-slate-400">
              Alterne entre <strong className="text-emerald-300">Modo Treino</strong> (gabarito imediato) e{" "}
              <strong className="text-amber-300">Modo Prova Oficial</strong> (cronometrado com boletim e histórico no SQLite)
            </p>
          </div>

          {/* Botões de Modo + Histórico */}
          <div className="flex flex-wrap items-center gap-2">
            <div className="inline-flex rounded-xl border border-slate-800 bg-slate-900 p-1">
              <button
                type="button"
                onClick={() => reiniciarSimulado("treino")}
                className={`rounded-lg px-3 py-1.5 text-xs font-bold transition ${
                  modoSimulado === "treino"
                    ? "bg-emerald-500 text-slate-950 shadow"
                    : "text-slate-300 hover:text-white"
                }`}
              >
                🎯 Modo Treino
              </button>
              <button
                type="button"
                onClick={() => reiniciarSimulado("prova")}
                className={`rounded-lg px-3 py-1.5 text-xs font-bold transition ${
                  modoSimulado === "prova"
                    ? "bg-amber-500 text-slate-950 shadow"
                    : "text-slate-300 hover:text-white"
                }`}
              >
                ⏱️ Modo Prova Oficial
              </button>
            </div>

            <button
              type="button"
              onClick={() => setMostrarHistorico((v) => !v)}
              className={`inline-flex items-center gap-1.5 rounded-xl border px-3 py-1.5 text-xs font-bold transition ${
                mostrarHistorico
                  ? "border-violet-400 bg-violet-500/20 text-violet-200"
                  : "border-slate-700 bg-slate-900 text-slate-200 hover:border-violet-400/50"
              }`}
            >
              <BarChart3 className="h-3.5 w-3.5 text-violet-400" />
              Histórico ({historico.length})
            </button>
          </div>
        </div>

        {/* Barra de Placar e Ações de Entrega */}
        <div className="mt-3 flex flex-wrap items-center justify-between gap-2.5 border-t border-slate-800/80 pt-3">
          <div className="flex flex-wrap items-center gap-2">
            <div className="rounded-xl border border-slate-800 bg-slate-900 px-3 py-1.5 text-xs">
              <span className="text-slate-400">Marcadas: </span>
              <strong className="text-slate-100">
                {totalRespondidas} / {questoes.length}
              </strong>
            </div>

            {(modoSimulado === "treino" || provaFinalizada) && (
              <>
                <div className="rounded-xl border border-emerald-500/30 bg-emerald-500/10 px-3 py-1.5 text-xs">
                  <span className="text-emerald-300">Acertos: </span>
                  <strong className="text-emerald-200">
                    {totalAcertos} / {questoes.length} ({percentual}%)
                  </strong>
                </div>
                <div className="rounded-xl border border-amber-500/30 bg-amber-500/10 px-3 py-1.5 text-xs">
                  <span className="text-amber-300">Nota Oficial: </span>
                  <strong className="text-amber-200">{nota10} / 10.0</strong>
                </div>
              </>
            )}
          </div>

          <div className="flex flex-wrap items-center gap-2">
            {modoSimulado === "prova" && !provaFinalizada && (
              <button
                type="button"
                disabled={totalRespondidas === 0 || salvandoNota}
                onClick={() => void finalizarProvaOficial()}
                className="inline-flex items-center gap-1.5 rounded-xl bg-amber-500 px-4 py-1.5 text-xs font-extrabold text-slate-950 shadow-md transition hover:bg-amber-400 disabled:opacity-40"
              >
                <Flag className="h-3.5 w-3.5" />
                Finalizar e Entregar Prova ({totalRespondidas}/{questoes.length})
              </button>
            )}

            {modoSimulado === "treino" &&
              totalRespondidas > 0 &&
              !notaSalvaAtual && (
                <button
                  type="button"
                  disabled={salvandoNota}
                  onClick={() => void registrarResultadoNoBanco("treino")}
                  className="inline-flex items-center gap-1.5 rounded-xl border border-emerald-500/50 bg-emerald-500/15 px-3 py-1.5 text-xs font-bold text-emerald-200 hover:bg-emerald-500/25"
                >
                  <Save className="h-3.5 w-3.5" />
                  {salvandoNota ? "Salvando..." : "Salvar Nota no Histórico"}
                </button>
              )}

            {notaSalvaAtual && (
              <span className="inline-flex items-center gap-1 rounded-xl bg-emerald-500/15 px-3 py-1.5 text-xs font-bold text-emerald-300">
                <Check className="h-3.5 w-3.5" />
                Salvo no Histórico SQLite!
              </span>
            )}

            <button
              type="button"
              onClick={() => reiniciarSimulado()}
              className="inline-flex items-center gap-1 rounded-xl border border-slate-700 bg-slate-900 px-3 py-1.5 text-xs font-medium text-slate-300 hover:border-amber-400/50 hover:text-amber-200"
            >
              <RotateCcw className="h-3.5 w-3.5" />
              Reiniciar
            </button>
          </div>
        </div>
      </div>

      {/* Boletim Oficial de Entrega da Prova */}
      {modoSimulado === "prova" && provaFinalizada && (
        <div className="rounded-2xl border border-amber-500/50 bg-gradient-to-r from-slate-950 via-amber-950/25 to-slate-950 p-5 shadow-xl">
          <div className="flex flex-wrap items-center justify-between gap-4">
            <div className="flex items-center gap-3">
              <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-amber-500/20 text-amber-300 ring-1 ring-amber-500/40">
                <Trophy className="h-6 w-6" />
              </div>
              <div>
                <span className="text-[11px] font-extrabold uppercase tracking-wider text-amber-300">
                  Boletim Oficial da Prova Cronometrada
                </span>
                <h4 className="text-lg font-extrabold text-white">
                  Nota Final: {nota10} / 10.0 ({totalAcertos} de {questoes.length} questões · {percentual}%)
                </h4>
                <p className="text-xs text-slate-300">
                  Tempo total: <strong>{formatarTempo(tempoSegundos)}</strong> · Todas as resoluções passo a passo foram liberadas abaixo.
                </p>
              </div>
            </div>

            {temasParaRevisar.length > 0 && (
              <div className="max-w-md rounded-xl border border-slate-800 bg-slate-950/80 p-3">
                <span className="text-[11px] font-bold uppercase tracking-wider text-rose-300">
                  Tópicos recomendados para revisão ({temasParaRevisar.length}):
                </span>
                <div className="mt-1.5 flex flex-wrap gap-1">
                  {temasParaRevisar.slice(0, 5).map((t) => (
                    <span
                      key={t}
                      className="rounded-md bg-rose-500/15 px-2 py-0.5 text-[11px] font-medium text-rose-200"
                    >
                      {t}
                    </span>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>
      )}

      {/* Gaveta de Histórico de Notas no SQLite */}
      {mostrarHistorico && (
        <div className="rounded-2xl border border-violet-500/35 bg-slate-950/90 p-4 shadow-xl">
          <div className="mb-3 flex items-center justify-between">
            <div className="flex items-center gap-2">
              <BarChart3 className="h-4 w-4 text-violet-400" />
              <h4 className="text-sm font-bold text-violet-200">
                Histórico de Tentativas Salvas no SQLite ({historico.length})
              </h4>
            </div>
            <button
              type="button"
              onClick={() => setMostrarHistorico(false)}
              className="text-xs text-slate-400 hover:text-white"
            >
              Fechar
            </button>
          </div>

          {historico.length === 0 ? (
            <p className="text-xs text-slate-400">
              Nenhuma tentativa registrada ainda para esta matéria. Finalize uma Prova Oficial ou clique em "Salvar Nota no Histórico".
            </p>
          ) : (
            <div className="grid gap-2 sm:grid-cols-2 lg:grid-cols-3">
              {historico.map((item) => (
                <div
                  key={item.id}
                  className="rounded-xl border border-slate-800 bg-slate-900/80 p-3 text-xs"
                >
                  <div className="flex items-center justify-between">
                    <span
                      className={`rounded-md px-2 py-0.5 font-bold uppercase ${
                        item.modo === "prova"
                          ? "bg-amber-500/20 text-amber-300"
                          : "bg-emerald-500/20 text-emerald-300"
                      }`}
                    >
                      {item.modo === "prova" ? "Prova Oficial" : "Modo Treino"}
                    </span>
                    <span className="font-mono text-slate-400">
                      ⏱ {formatarTempo(item.tempo_segundos)}
                    </span>
                  </div>
                  <div className="mt-2 flex items-baseline justify-between">
                    <strong className="text-base text-white">
                      Nota {item.nota_10.toFixed(1)} / 10
                    </strong>
                    <span className="text-emerald-300">
                      {item.acertos}/{item.total_questoes} ({item.percentual}%)
                    </span>
                  </div>
                  <p className="mt-1 text-[11px] text-slate-400">
                    {new Date(item.criado_em).toLocaleString("pt-BR")}
                  </p>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Filtro por Tema + Mapa de Questões 1..20 */}
      <div className="rounded-2xl border border-slate-800 bg-slate-950/70 p-3.5">
        <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
          <div className="flex items-center gap-1.5 text-xs text-slate-300">
            <Filter className="h-3.5 w-3.5 text-cyan-400" />
            <span className="font-semibold">Filtrar por tópico:</span>
          </div>
          <select
            value={temaFiltro}
            onChange={(e) => {
              setTemaFiltro(e.target.value);
              setIndiceAtual(0);
            }}
            className="rounded-xl border border-slate-700 bg-slate-900 px-3 py-1 text-xs text-slate-100 focus:border-emerald-500 focus:outline-none"
          >
            {temasDisponiveis.map((t) => (
              <option key={t} value={t}>
                {t === "TODOS" ? `Todas as Questões (${questoes.length})` : t}
              </option>
            ))}
          </select>
        </div>

        {/* Grade numerada 1 a 20 */}
        <div className="flex flex-wrap gap-1.5">
          {questoesFiltradas.map((q, idx) => {
            const resp = respostas[q.id];
            const respondida = resp !== undefined;
            const acertou = respondida && resp === q.correta_indice;
            const ativa = idx === indiceAtual;

            let corBtn =
              "border-slate-800 bg-slate-900/90 text-slate-400 hover:border-slate-600 hover:text-slate-200";
            if (respondida) {
              if (modoSimulado === "prova" && !provaFinalizada) {
                corBtn =
                  "border-sky-500/60 bg-sky-500/20 text-sky-200 font-bold";
              } else {
                corBtn = acertou
                  ? "border-emerald-500/60 bg-emerald-500/20 text-emerald-200 font-bold"
                  : "border-rose-500/60 bg-rose-500/20 text-rose-200 font-bold";
              }
            }
            if (ativa) {
              corBtn += " ring-2 ring-sky-400 border-sky-400 text-white";
            }

            return (
              <button
                key={q.id}
                type="button"
                onClick={() => setIndiceAtual(idx)}
                className={`flex h-8 w-8 items-center justify-center rounded-lg border text-xs transition ${corBtn}`}
                title={`Questão ${q.numero}: ${q.tema}`}
              >
                {q.numero}
              </button>
            );
          })}
        </div>
      </div>

      {/* Cartão da Questão Atual */}
      <div className="rounded-2xl border border-slate-700/80 bg-slate-950/95 p-5 sm:p-6 shadow-xl">
        <div className="mb-3.5 flex flex-wrap items-center justify-between gap-2">
          <div className="flex flex-wrap items-center gap-2">
            <span className="rounded-lg bg-emerald-500/20 px-2.5 py-1 text-xs font-bold text-emerald-300 ring-1 ring-emerald-500/30">
              Questão {questaoAtual.numero} de {questoes.length}
            </span>
            <span className="rounded-lg bg-slate-800 px-2.5 py-1 text-xs font-semibold text-sky-300">
              {questaoAtual.tema}
            </span>
            <span
              className={`rounded-lg px-2.5 py-0.5 text-[11px] font-bold ${
                questaoAtual.dificuldade === "Fácil"
                  ? "bg-emerald-950 text-emerald-300"
                  : questaoAtual.dificuldade === "Difícil"
                  ? "bg-rose-950 text-rose-300"
                  : "bg-amber-950 text-amber-300"
              }`}
            >
              Nível {questaoAtual.dificuldade}
            </span>
          </div>

          {onPerguntarAoProfessor && (
            <button
              type="button"
              onClick={() => perguntarQuestaoAoProfessor(questaoAtual)}
              className="inline-flex items-center gap-1.5 rounded-xl border border-cyan-500/40 bg-cyan-500/15 px-3 py-1 text-xs font-bold text-cyan-200 transition hover:bg-cyan-500/25"
            >
              <MessageSquarePlus className="h-3.5 w-3.5 text-cyan-300" />
              Perguntar ao Prof. Atlas sobre esta Questão
            </button>
          )}
        </div>

        {/* Enunciado formatado em Markdown */}
        <div className="lousa-markdown mb-4 text-sm font-medium leading-relaxed text-slate-100 sm:text-base">
          <ReactMarkdown
            remarkPlugins={[remarkGfm, remarkMath]}
            rehypePlugins={[rehypeKatex]}
          >
            {questaoAtual.enunciado}
          </ReactMarkdown>
        </div>

        {/* Bloco de Código / Cenário da Questão + Botão Executar Código */}
        {questaoAtual.codigo_c && (
          <div className="mb-5 overflow-hidden rounded-xl border border-amber-500/35 bg-[#060d17] shadow-lg">
            <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-800 bg-slate-900/90 px-4 py-2">
              <span className="inline-flex items-center gap-1.5 text-[11px] font-bold uppercase tracking-wider text-amber-300">
                <Terminal className="h-3.5 w-3.5 text-amber-400" />
                {labelCodigoQuestao}
              </span>
              <div className="flex items-center gap-2">
                {!ehRedes && (
                  <button
                    type="button"
                    disabled={executandoQuestaoId === questaoAtual.id}
                    onClick={() => void executarCodigoDaQuestao(questaoAtual)}
                    className="inline-flex items-center gap-1 rounded-lg bg-emerald-500 px-2.5 py-0.5 text-[11px] font-extrabold text-slate-950 transition hover:bg-emerald-400 disabled:opacity-50"
                  >
                    {executandoQuestaoId === questaoAtual.id ? (
                      <Loader2 className="h-3 w-3 animate-spin" />
                    ) : (
                      <Play className="h-3 w-3" />
                    )}
                    {executandoQuestaoId === questaoAtual.id
                      ? "Executando..."
                      : "Executar Trecho"}
                  </button>
                )}
                <button
                  type="button"
                  onClick={() =>
                    void copiarCodigoQuestao(questaoAtual.codigo_c)
                  }
                  className="inline-flex items-center gap-1 rounded-lg border border-slate-700 bg-slate-950 px-2.5 py-0.5 text-[11px] font-medium text-slate-300 hover:border-amber-400/50 hover:text-amber-200"
                >
                  {copiado ? (
                    <Check className="h-3 w-3 text-emerald-400" />
                  ) : (
                    <Copy className="h-3 w-3" />
                  )}
                  {copiado ? "Copiado!" : "Copiar"}
                </button>
              </div>
            </div>
            <pre className="overflow-x-auto p-4 font-mono text-xs leading-relaxed text-emerald-200 sm:text-sm">
              <code>{questaoAtual.codigo_c}</code>
            </pre>

            {/* Saída do Executor Inline na Questão */}
            {resultadoExecAtual && (
              <div className="border-t border-slate-800 bg-slate-950/95 px-4 py-3 font-mono text-xs">
                <div className="mb-1 flex items-center justify-between text-[11px] text-slate-400">
                  <span className="font-bold text-emerald-300">
                    ▶ Saída Real ({resultadoExecAtual.linguagem} ·{" "}
                    {resultadoExecAtual.tempo_ms} ms):
                  </span>
                  <button
                    type="button"
                    onClick={() =>
                      setResultadosCodigo((prev) => {
                        const copia = { ...prev };
                        delete copia[questaoAtual.id];
                        return copia;
                      })
                    }
                    className="hover:text-white"
                  >
                    Fechar
                  </button>
                </div>
                {resultadoExecAtual.stdout ? (
                  <pre className="whitespace-pre-wrap text-emerald-200">
                    {resultadoExecAtual.stdout}
                  </pre>
                ) : (
                  !resultadoExecAtual.stderr && (
                    <p className="italic text-slate-400">
                      (Trecho compilado e executado sem saída de console)
                    </p>
                  )
                )}
                {resultadoExecAtual.stderr && (
                  <pre className="mt-1 whitespace-pre-wrap text-rose-300">
                    {resultadoExecAtual.stderr}
                  </pre>
                )}
              </div>
            )}
          </div>
        )}

        {/* 5 Alternativas: A, B, C, D, E */}
        <div className="space-y-2.5">
          {questaoAtual.alternativas.map((alt, idx) => {
            const letra = LETRAS[idx] || String.fromCharCode(65 + idx);
            const ehCorreta = idx === questaoAtual.correta_indice;
            const foiEscolhida = idx === escolhaAtual;

            let estilo =
              "border-slate-700/80 bg-slate-900/75 text-slate-100 hover:border-sky-400/60 hover:bg-slate-800/85";
            let badgeLetra = "bg-slate-800 text-slate-200 border-slate-700";

            if (modoSimulado === "prova" && !provaFinalizada) {
              if (foiEscolhida) {
                estilo =
                  "border-sky-400 bg-sky-500/15 text-sky-50 ring-1 ring-sky-400/50";
                badgeLetra =
                  "bg-sky-400 text-slate-950 border-sky-300 font-extrabold";
              }
            } else if (exibirGabarito) {
              if (ehCorreta) {
                estilo =
                  "border-emerald-500 bg-emerald-500/15 text-emerald-50 ring-1 ring-emerald-500/40";
                badgeLetra =
                  "bg-emerald-500 text-slate-950 border-emerald-400 font-extrabold";
              } else if (foiEscolhida) {
                estilo =
                  "border-rose-500 bg-rose-500/15 text-rose-100 ring-1 ring-rose-500/40";
                badgeLetra =
                  "bg-rose-500 text-white border-rose-400 font-extrabold";
              } else {
                estilo = "border-slate-800/80 bg-slate-950/40 text-slate-400";
                badgeLetra = "bg-slate-900 text-slate-500 border-slate-800";
              }
            }

            const desabilitarClique =
              (modoSimulado === "treino" && jaRespondeu) ||
              (modoSimulado === "prova" && provaFinalizada);

            return (
              <button
                key={idx}
                type="button"
                disabled={desabilitarClique}
                onClick={() => selecionarAlternativa(idx)}
                className={`flex w-full items-center justify-between gap-3 rounded-xl border p-3.5 text-left text-sm transition ${estilo}`}
              >
                <div className="flex items-start gap-3">
                  <span
                    className={`mt-0.5 flex h-6 w-6 shrink-0 items-center justify-center rounded-lg border text-xs font-semibold ${badgeLetra}`}
                  >
                    {letra}
                  </span>
                  <div className="lousa-markdown flex-1 leading-relaxed [&>p]:mb-0">
                    <ReactMarkdown
                      remarkPlugins={[remarkGfm, remarkMath]}
                      rehypePlugins={[rehypeKatex]}
                    >
                      {alt}
                    </ReactMarkdown>
                  </div>
                </div>
                {exibirGabarito && ehCorreta && (
                  <CheckCircle2 className="h-5 w-5 shrink-0 text-emerald-400" />
                )}
                {exibirGabarito && foiEscolhida && !ehCorreta && (
                  <XCircle className="h-5 w-5 shrink-0 text-rose-400" />
                )}
              </button>
            );
          })}
        </div>

        {/* RESOLUÇÃO COMPLETA DO PROFESSOR */}
        {exibirGabarito && (
          <div
            className={`mt-6 overflow-hidden rounded-2xl border shadow-xl ${
              escolhaAtual === questaoAtual.correta_indice
                ? "border-emerald-500/50 bg-emerald-950/25"
                : "border-amber-500/50 bg-amber-950/25"
            }`}
          >
            <div
              className={`flex flex-wrap items-center justify-between gap-2 border-b px-5 py-3 ${
                escolhaAtual === questaoAtual.correta_indice
                  ? "border-emerald-500/30 bg-emerald-950/50 text-emerald-200"
                  : "border-amber-500/30 bg-amber-950/50 text-amber-200"
              }`}
            >
              <div className="flex items-center gap-2">
                <Sparkles className="h-4 w-4 shrink-0" />
                <strong className="text-sm sm:text-base">
                  {escolhaAtual === questaoAtual.correta_indice
                    ? `✅ Resposta Correta! (Alternativa ${LETRAS[questaoAtual.correta_indice]}) — Resolução Completa`
                    : escolhaAtual !== undefined
                    ? `❌ Você marcou a Alternativa ${LETRAS[escolhaAtual]} — O Gabarito Correto é a Alternativa ${LETRAS[questaoAtual.correta_indice]}`
                    : `📌 Questão não respondida — O Gabarito Correto é a Alternativa ${LETRAS[questaoAtual.correta_indice]}`}
                </strong>
              </div>
              <span className="inline-flex items-center gap-1 rounded-lg bg-slate-950/60 px-2.5 py-1 text-[11px] font-semibold text-cyan-300">
                <Code2 className="h-3.5 w-3.5" />
                Gabarito Comentado & Código Passo a Passo
              </span>
            </div>

            <div className="lousa-markdown space-y-3 p-5 text-sm leading-relaxed text-slate-100 sm:text-[15px]">
              <ReactMarkdown
                remarkPlugins={[remarkGfm, remarkMath]}
                rehypePlugins={[rehypeKatex]}
              >
                {questaoAtual.explicacao}
              </ReactMarkdown>
            </div>
          </div>
        )}

        {/* Rodapé de Navegação Anterior / Próxima */}
        <div className="mt-6 flex items-center justify-between border-t border-slate-800 pt-4">
          <button
            type="button"
            disabled={indiceAtual <= 0}
            onClick={() => setIndiceAtual((i) => Math.max(0, i - 1))}
            className="inline-flex items-center gap-1.5 rounded-xl border border-slate-700 bg-slate-900 px-4 py-2 text-xs font-semibold text-slate-200 hover:bg-slate-800 disabled:opacity-35"
          >
            <ChevronLeft className="h-4 w-4" />
            Questão Anterior
          </button>

          <span className="text-xs font-medium text-slate-400">
            Questão {indiceAtual + 1} de {questoesFiltradas.length}
          </span>

          <button
            type="button"
            disabled={indiceAtual >= questoesFiltradas.length - 1}
            onClick={() =>
              setIndiceAtual((i) =>
                Math.min(questoesFiltradas.length - 1, i + 1)
              )
            }
            className="inline-flex items-center gap-1.5 rounded-xl bg-emerald-500 px-4 py-2 text-xs font-bold text-slate-950 hover:bg-emerald-400 disabled:opacity-35"
          >
            Próxima Questão
            <ChevronRight className="h-4 w-4" />
          </button>
        </div>
      </div>
    </div>
  );
}
