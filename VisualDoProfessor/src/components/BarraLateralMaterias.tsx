import { Award, CheckCircle2, Code2, Play, Presentation, Trophy } from "lucide-react";

import type { Materia, ModuloMateria } from "../types/professor";

interface BarraLateralMateriasProps {
  materiaAtiva: Materia | null;
  moduloAtivo: ModuloMateria | null;
  onSelecionarModulo: (modulo: ModuloMateria) => void;
  onIniciarAulaModulo: (modulo: ModuloMateria) => void;
  onAbrirSimulado: () => void;
}

export function BarraLateralMaterias({
  materiaAtiva,
  moduloAtivo,
  onSelecionarModulo,
  onIniciarAulaModulo,
  onAbrirSimulado,
}: BarraLateralMateriasProps) {
  const progresso = materiaAtiva?.progresso;
  const totalModulos = materiaAtiva?.modulos.length || 0;
  const visitados = progresso?.modulos_visitados.length || 0;
  const taxaAcertos =
    progresso && progresso.quizzes_tentados > 0
      ? Math.round((progresso.quizzes_acertos / progresso.quizzes_tentados) * 100)
      : null;

  return (
    <aside className="flex h-full min-h-0 flex-col gap-3 rounded-2xl border border-slate-800 bg-slate-900/80 p-3">
      {/* Cabeçalho da Disciplina Ativa + Atalho do Simulado 20 Questões */}
      {materiaAtiva && (
        <div className="rounded-xl border border-emerald-500/30 bg-gradient-to-br from-slate-900 via-slate-950 to-emerald-950/40 p-3">
          <div className="flex items-center justify-between gap-2">
            <span className="rounded-md bg-emerald-500/20 px-2 py-0.5 text-[10px] font-bold uppercase tracking-wider text-emerald-300">
              {materiaAtiva.codigo} · {totalModulos} Módulos
            </span>
            <span className="inline-flex items-center gap-1 text-[11px] font-medium text-amber-300">
              <Code2 className="h-3.5 w-3.5" />
              {materiaAtiva.id === "estruturas_de_dados_1"
                ? "100% em C"
                : materiaAtiva.id === "modelos_linguagem_3"
                ? "C# e .NET"
                : "TCP/IP & OSI"}
            </span>
          </div>
          <h2 className="mt-1.5 text-sm font-bold text-slate-100">
            {materiaAtiva.nome}
          </h2>
          <button
            type="button"
            onClick={onAbrirSimulado}
            className="mt-2.5 flex w-full items-center justify-center gap-1.5 rounded-xl bg-violet-500 px-3 py-2 text-xs font-bold text-slate-950 shadow-sm transition hover:bg-violet-400"
          >
            <Award className="h-4 w-4" />
            Abrir Simulado (20 Questões A–E)
          </button>
        </div>
      )}

      {/* Lista de Módulos da Disciplina */}
      {materiaAtiva && (
        <div className="flex min-h-0 flex-1 flex-col">
          <p className="mb-2 px-1 text-[11px] font-bold uppercase tracking-wider text-slate-400">
            Roteiro de Aulas & Slides
          </p>
          <div className="min-h-0 flex-1 space-y-2 overflow-y-auto pr-1">
            {materiaAtiva.modulos.map((mod) => {
              const ativo = mod.id === moduloAtivo?.id;
              const jaVisitado = progresso?.modulos_visitados.includes(mod.id);
              return (
                <div
                  key={mod.id}
                  className={`rounded-xl border transition ${
                    ativo
                      ? "border-emerald-500/60 bg-emerald-500/10 shadow-sm"
                      : "border-slate-800/90 bg-slate-950/50 hover:border-slate-700"
                  }`}
                >
                  <button
                    type="button"
                    onClick={() => onSelecionarModulo(mod)}
                    className="flex w-full items-start gap-2.5 p-2.5 text-left"
                  >
                    <span
                      className={`mt-0.5 flex h-6 w-6 shrink-0 items-center justify-center rounded-lg text-xs font-bold ${
                        ativo
                          ? "bg-emerald-500 text-slate-950"
                          : jaVisitado
                          ? "bg-emerald-500/20 text-emerald-300"
                          : "bg-slate-800 text-slate-400"
                      }`}
                    >
                      {jaVisitado && !ativo ? (
                        <CheckCircle2 className="h-3.5 w-3.5" />
                      ) : (
                        mod.ordem
                      )}
                    </span>
                    <div className="min-w-0 flex-1">
                      <p className="text-xs font-bold leading-snug text-slate-100">
                        {mod.titulo}
                      </p>
                      <div className="mt-1.5 flex flex-wrap gap-1">
                        {mod.topicos.slice(0, 2).map((topico, idx) => (
                          <span
                            key={idx}
                            className="rounded bg-slate-800/90 px-1.5 py-0.5 text-[10px] text-slate-300"
                          >
                            {topico}
                          </span>
                        ))}
                      </div>
                    </div>
                  </button>
                  {ativo && (
                    <div className="flex gap-1.5 border-t border-emerald-500/20 px-2.5 py-2">
                      <button
                        type="button"
                        onClick={() => onSelecionarModulo(mod)}
                        className="flex flex-1 items-center justify-center gap-1 rounded-lg border border-emerald-500/30 bg-emerald-500/15 px-2 py-1.5 text-[11px] font-semibold text-emerald-200 hover:bg-emerald-500/25"
                      >
                        <Presentation className="h-3.5 w-3.5" />
                        Ver Slides
                      </button>
                      <button
                        type="button"
                        onClick={() => onIniciarAulaModulo(mod)}
                        className="flex flex-1 items-center justify-center gap-1 rounded-lg bg-sky-500/25 px-2 py-1.5 text-[11px] font-semibold text-sky-200 hover:bg-sky-500/35"
                      >
                        <Play className="h-3.5 w-3.5" />
                        Explicar no Chat
                      </button>
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        </div>
      )}

      {/* Cartão de Desempenho */}
      {materiaAtiva && (
        <div className="rounded-xl border border-slate-800 bg-slate-950/80 p-3 text-xs">
          <div className="mb-1.5 flex items-center justify-between font-semibold text-slate-200">
            <span className="inline-flex items-center gap-1.5">
              <Trophy className="h-3.5 w-3.5 text-amber-400" />
              Desempenho ({materiaAtiva.codigo})
            </span>
            <span className="text-emerald-300">
              {visitados}/{totalModulos} módulos
            </span>
          </div>
          <div className="h-1.5 w-full overflow-hidden rounded-full bg-slate-800">
            <div
              className="h-full rounded-full bg-emerald-500 transition-all"
              style={{
                width: `${totalModulos > 0 ? Math.min(100, Math.round((visitados / totalModulos) * 100)) : 0}%`,
              }}
            />
          </div>
          <div className="mt-2 flex items-center justify-between text-[11px] text-slate-400">
            <span>
              Questões respondidas: {progresso?.quizzes_acertos ?? 0}/{progresso?.quizzes_tentados ?? 0}
            </span>
            {taxaAcertos !== null && (
              <span className="font-bold text-amber-300">{taxaAcertos}% acerto</span>
            )}
          </div>
        </div>
      )}
    </aside>
  );
}
