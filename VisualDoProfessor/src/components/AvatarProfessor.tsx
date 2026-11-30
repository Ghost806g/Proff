import {
  FileDown,
  Maximize2,
  Minimize2,
  PanelLeftClose,
  PanelLeftOpen,
  PanelRightClose,
  PanelRightOpen,
} from "lucide-react";
import type { EstadoAvatar } from "../types/professor";

interface AvatarProfessorProps {
  expressao: EstadoAvatar;
  carregando: boolean;
  provedorUsado?: string;
  modeloUsado?: string;
  tituloAula?: string;
  subtituloMateria?: string;
  ehRedes?: boolean;
  mostrarTrilha?: boolean;
  mostrarChat?: boolean;
  onAlternarTrilha?: () => void;
  onAlternarChat?: () => void;
  onAlternarFoco?: () => void;
  onAbrirExportarPDF?: () => void;
}

const LABELS_ESTADO: Record<EstadoAvatar, { texto: string; cor: string }> = {
  explicando: {
    texto: "Explicando o slide",
    cor: "text-emerald-300 bg-emerald-500/15 border-emerald-500/30",
  },
  pensando: {
    texto: "Formulando resposta...",
    cor: "text-amber-300 bg-amber-500/15 border-amber-500/30",
  },
  escrevendo: {
    texto: "Apresentando slide",
    cor: "text-sky-300 bg-sky-500/15 border-sky-500/30",
  },
  celebrando: {
    texto: "Mandou muito bem!",
    cor: "text-yellow-300 bg-yellow-500/15 border-yellow-500/30",
  },
  incentivando: {
    texto: "Vamos revisar juntos!",
    cor: "text-violet-300 bg-violet-500/15 border-violet-500/30",
  },
  pesquisando: {
    texto: "Consultando slides...",
    cor: "text-cyan-300 bg-cyan-500/15 border-cyan-500/30",
  },
  ouvindo: {
    texto: "Pronto para dúvidas",
    cor: "text-slate-300 bg-slate-500/15 border-slate-500/30",
  },
};

export function AvatarProfessor({
  expressao,
  carregando,
  tituloAula,
  subtituloMateria,
  ehRedes = false,
  mostrarTrilha = true,
  mostrarChat = true,
  onAlternarTrilha,
  onAlternarChat,
  onAlternarFoco,
  onAbrirExportarPDF,
}: AvatarProfessorProps) {
  const estadoEfetivo: EstadoAvatar = carregando ? "pensando" : expressao;
  const info = LABELS_ESTADO[estadoEfetivo] || LABELS_ESTADO.explicando;
  const classeCorpo =
    estadoEfetivo === "celebrando" ? "anim-celebrar" : "anim-respirar";

  return (
    <div className="flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-slate-800 bg-slate-900/90 px-4 py-2.5 shadow-md backdrop-blur">
      {/* Esquerda: Avatar do Prof. Atlas + Título da Aula ao lado dele */}
      <div className="flex min-w-0 flex-1 items-center gap-3.5">
        <div className="relative h-13 w-13 shrink-0 rounded-2xl border border-emerald-500/35 bg-gradient-to-br from-slate-800 via-slate-900 to-emerald-950/60 p-1 shadow-inner">
          <svg
            viewBox="0 0 120 120"
            className={`h-full w-full ${classeCorpo}`}
            aria-label={`Avatar do professor: ${info.texto}`}
          >
            <circle
              cx="60"
              cy="60"
              r="54"
              fill="none"
              stroke={
                estadoEfetivo === "pensando" || estadoEfetivo === "pesquisando"
                  ? "#38bdf8"
                  : estadoEfetivo === "celebrando"
                  ? "#facc15"
                  : "#10b981"
              }
              strokeWidth="2"
              strokeOpacity="0.35"
            />
            <path
              d="M22 114 C22 88 38 80 60 80 C82 80 98 88 98 114 Z"
              fill="#1e293b"
              stroke="#334155"
              strokeWidth="2"
            />
            <path d="M48 81 L60 103 L72 81 Z" fill="#f8fafc" />
            <path d="M57 86 L63 86 L62 106 L60 110 L58 106 Z" fill="#10b981" />
            <rect x="52" y="68" width="16" height="15" rx="6" fill="#f1c29b" />
            <ellipse cx="60" cy="50" rx="25" ry="27" fill="#f6cca8" />
            <path
              d="M35 45 C34 24 47 16 61 17 C76 17 86 27 85 45 C81 33 72 29 60 30 C49 29 39 34 35 45 Z"
              fill="#1e293b"
            />
            <path
              d="M43 39 Q49 36 54 39"
              stroke="#1e293b"
              strokeWidth="2.4"
              fill="none"
              strokeLinecap="round"
            />
            <path
              d="M66 39 Q71 36 77 39"
              stroke="#1e293b"
              strokeWidth="2.4"
              fill="none"
              strokeLinecap="round"
            />
            <g className="anim-piscar">
              <circle cx="49" cy="48" r="3.2" fill="#0f172a" />
              <circle cx="71" cy="48" r="3.2" fill="#0f172a" />
              <circle cx="50" cy="46.8" r="1" fill="#ffffff" />
              <circle cx="72" cy="46.8" r="1" fill="#ffffff" />
            </g>
            <rect
              x="40"
              y="42"
              width="17"
              height="12"
              rx="4"
              fill="none"
              stroke="#334155"
              strokeWidth="2.2"
            />
            <rect
              x="63"
              y="42"
              width="17"
              height="12"
              rx="4"
              fill="none"
              stroke="#334155"
              strokeWidth="2.2"
            />
            <line
              x1="57"
              y1="48"
              x2="63"
              y2="48"
              stroke="#334155"
              strokeWidth="2.2"
            />
            {estadoEfetivo === "explicando" ? (
              <ellipse
                cx="60"
                cy="63"
                rx="6"
                ry="3.8"
                fill="#7c2d12"
                className="anim-falar"
              />
            ) : (
              <path
                d="M52 61 Q60 68 68 61"
                fill="none"
                stroke="#7c2d12"
                strokeWidth="2.5"
                strokeLinecap="round"
              />
            )}
          </svg>
        </div>

        {/* Título da Aula jogado para cima, junto do Prof. Atlas */}
        <div className="min-w-0 flex-1">
          <div className="flex flex-wrap items-center gap-2">
            <span className="text-xs font-extrabold text-emerald-300">
              Prof. Atlas
            </span>
            <span
              className={`inline-flex items-center gap-1 rounded-full border px-2 py-0.5 text-[11px] font-medium ${info.cor}`}
            >
              <span className="h-1.5 w-1.5 rounded-full bg-current" />
              {info.texto}
            </span>
            <span
              className={`rounded-md px-2 py-0.5 text-[10px] font-bold uppercase tracking-wider ${
                ehRedes
                  ? "bg-sky-500/20 text-sky-300"
                  : "bg-emerald-500/20 text-emerald-300"
              }`}
            >
              {subtituloMateria || (ehRedes ? "Redes TCP/IP" : "Linguagem C")}
            </span>
          </div>
          <h2 className="mt-0.5 truncate text-base font-extrabold text-white sm:text-lg">
            {tituloAula || "Selecione uma aula para iniciar os slides"}
          </h2>
        </div>
      </div>

      {/* Direita: Controles Rápidos da Lousa e PDF (Economizando uma barra inteira!) */}
      <div className="flex flex-wrap items-center gap-1.5">
        {onAbrirExportarPDF && (
          <button
            type="button"
            onClick={onAbrirExportarPDF}
            className="inline-flex items-center gap-1.5 rounded-xl border border-emerald-400/50 bg-emerald-500/20 px-3 py-1.5 text-xs font-bold text-emerald-100 shadow-sm transition hover:bg-emerald-500/30"
          >
            <FileDown className="h-3.5 w-3.5 text-emerald-300" />
            <span>Baixar PDF</span>
          </button>
        )}

        {onAlternarTrilha && (
          <button
            type="button"
            onClick={onAlternarTrilha}
            className={`inline-flex items-center gap-1 rounded-xl border px-2.5 py-1.5 text-xs font-medium transition ${
              mostrarTrilha
                ? "border-slate-700/70 bg-slate-950/80 text-slate-300 hover:border-emerald-500/40"
                : "border-emerald-500/50 bg-emerald-500/20 text-emerald-200"
            }`}
          >
            {mostrarTrilha ? (
              <PanelLeftClose className="h-3.5 w-3.5" />
            ) : (
              <PanelLeftOpen className="h-3.5 w-3.5" />
            )}
            <span className="hidden xl:inline">
              {mostrarTrilha ? "Esconder Módulos" : "Módulos"}
            </span>
          </button>
        )}

        {onAlternarFoco && (
          <button
            type="button"
            onClick={onAlternarFoco}
            className={`inline-flex items-center gap-1 rounded-xl border px-3 py-1.5 text-xs font-bold transition ${
              !mostrarTrilha && !mostrarChat
                ? "border-amber-400/60 bg-amber-500/20 text-amber-200"
                : "border-slate-700 bg-slate-950/90 text-slate-200 hover:border-emerald-400/50"
            }`}
          >
            {!mostrarTrilha && !mostrarChat ? (
              <>
                <Minimize2 className="h-3.5 w-3.5" />
                <span>Restaurar Laterais</span>
              </>
            ) : (
              <>
                <Maximize2 className="h-3.5 w-3.5" />
                <span>Tela Cheia</span>
              </>
            )}
          </button>
        )}

        {onAlternarChat && (
          <button
            type="button"
            onClick={onAlternarChat}
            className={`inline-flex items-center gap-1 rounded-xl border px-2.5 py-1.5 text-xs font-medium transition ${
              mostrarChat
                ? "border-slate-700/70 bg-slate-950/80 text-slate-300 hover:border-emerald-500/40"
                : "border-emerald-500/50 bg-emerald-500/20 text-emerald-200"
            }`}
          >
            {mostrarChat ? (
              <PanelRightClose className="h-3.5 w-3.5" />
            ) : (
              <PanelRightOpen className="h-3.5 w-3.5" />
            )}
            <span className="hidden xl:inline">
              {mostrarChat ? "Esconder Chat" : "Chat"}
            </span>
          </button>
        )}
      </div>
    </div>
  );
}
