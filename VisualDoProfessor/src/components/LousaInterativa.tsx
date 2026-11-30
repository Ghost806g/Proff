import { useEffect, useRef, useState } from "react";
import ReactMarkdown from "react-markdown";
import rehypeKatex from "rehype-katex";
import remarkGfm from "remark-gfm";
import remarkMath from "remark-math";
import {
  Award,
  BookOpen,
  Check,
  ChevronLeft,
  ChevronRight,
  Code2,
  Copy,
  ExternalLink,
  FileDown,
  FileUp,
  GitBranch,
  Layers,
  Loader2,
  Maximize2,
  Play,
  Presentation,
  RotateCcw,
  Terminal,
  X,
} from "lucide-react";

import { api } from "../services/api";
import type {
  LousaConteudo,
  ResultadoExecucaoCodigo,
  SlideRealItem,
} from "../types/professor";
import { DiagramaMermaid } from "./DiagramaMermaid";
import { IlustracoesDidaticas } from "./IlustracoesDidaticas";
import { SimuladoPainel } from "./SimuladoPainel";

export type AbaLousa = "slides" | "codigo" | "diagrama" | "simulado" | "apostila";

interface LousaInterativaProps {
  lousa: LousaConteudo | null;
  materiaId: string;
  moduloId?: string | null;
  abaForcada?: AbaLousa | null;
  onLimparAbaForcada?: () => void;
  indiceAtual: number;
  totalQuadros: number;
  onMudarQuadro: (novoIndice: number) => void;
  onResponderQuiz: (acertou: boolean) => void;
  onAbrirExportarPDF?: () => void;
  onPerguntarAoProfessor?: (pergunta: string) => void;
}

export function LousaInterativa({
  lousa,
  materiaId,
  moduloId,
  abaForcada,
  onLimparAbaForcada,
  onResponderQuiz,
  onAbrirExportarPDF,
  onPerguntarAoProfessor,
}: LousaInterativaProps) {
  const [aba, setAba] = useState<AbaLousa>("slides");
  const [slidesDeck, setSlidesDeck] = useState<SlideRealItem[]>([]);
  const [slideIdx, setSlideIdx] = useState(0);
  const [carregandoSlides, setCarregandoSlides] = useState(false);
  const [importandoPdf, setImportandoPdf] = useState(false);
  const [zoomAberto, setZoomAberto] = useState(false);
  const [codigoCopiado, setCodigoCopiado] = useState(false);
  const [codigoEditavel, setCodigoEditavel] = useState("");
  const [entradaStdin, setEntradaStdin] = useState("");
  const [executandoCodigo, setExecutandoCodigo] = useState(false);
  const [resultadoExecucao, setResultadoExecucao] =
    useState<ResultadoExecucaoCodigo | null>(null);

  const fileInputRef = useRef<HTMLInputElement | null>(null);

  useEffect(() => {
    setCodigoEditavel(lousa?.codigo || "");
    setResultadoExecucao(null);
  }, [lousa?.codigo, moduloId, materiaId]);

  useEffect(() => {
    setSlideIdx(0);
    if (aba !== "simulado") {
      setAba("slides");
    }
  }, [moduloId]);

  useEffect(() => {
    if (abaForcada) {
      setAba(abaForcada);
      onLimparAbaForcada?.();
    }
  }, [abaForcada, onLimparAbaForcada]);

  // Carrega o Deck de Slides Unificado (Google Slides / PDF HD) do módulo ativo
  useEffect(() => {
    if (!moduloId) return;
    let cancelado = false;
    setCarregandoSlides(true);
    setSlideIdx(0);

    api
      .obterSlidesModulo(materiaId, moduloId)
      .then((res) => {
        if (cancelado) return;
        setSlidesDeck(res.slides_reais || []);
      })
      .catch(() => {
        if (!cancelado) setSlidesDeck([]);
      })
      .finally(() => {
        if (!cancelado) setCarregandoSlides(false);
      });

    return () => {
      cancelado = true;
    };
  }, [materiaId, moduloId]);

  // Setas do teclado (← e →) passam os slides diretamente
  useEffect(() => {
    const handler = (e: KeyboardEvent) => {
      const tag = (e.target as HTMLElement | null)?.tagName?.toLowerCase();
      if (tag === "input" || tag === "textarea" || tag === "select") return;
      if (aba !== "slides" || slidesDeck.length === 0) return;

      if (e.key === "ArrowRight") {
        setSlideIdx((i) => Math.min(slidesDeck.length - 1, i + 1));
      } else if (e.key === "ArrowLeft") {
        setSlideIdx((i) => Math.max(0, i - 1));
      } else if (e.key === "Escape" && zoomAberto) {
        setZoomAberto(false);
      }
    };
    window.addEventListener("keydown", handler);
    return () => window.removeEventListener("keydown", handler);
  }, [aba, slidesDeck.length, zoomAberto]);

  const handleUploadPdf = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file || !moduloId) return;
    setImportandoPdf(true);

    try {
      const base64 = await new Promise<string>((resolve, reject) => {
        const reader = new FileReader();
        reader.onload = () => resolve(String(reader.result || ""));
        reader.onerror = () => reject(new Error("Falha ao ler PDF."));
        reader.readAsDataURL(file);
      });

      const res = await api.importarPdfSlides(
        materiaId,
        moduloId,
        file.name,
        base64
      );
      setSlidesDeck(res.slides_reais || []);
      setSlideIdx(0);
    } catch {
      // mantém deck atual
    } finally {
      setImportandoPdf(false);
      if (fileInputRef.current) fileInputRef.current.value = "";
    }
  };

  if (!lousa) {
    return (
      <div className="lousa-moldura lousa-superficie flex h-full min-h-[500px] flex-col items-center justify-center rounded-2xl p-10 text-center">
        <Presentation className="mb-4 h-14 w-14 text-emerald-400/70" />
        <h2 className="text-2xl font-bold text-emerald-200">
          Apresentação de Slides & Simulado
        </h2>
        <p className="mt-2 max-w-lg text-base text-slate-300">
          Escolha um módulo à esquerda ou abra o Simulado de 20 Questões (A a E) no topo para começar.
        </p>
      </div>
    );
  }

  const temDiagrama = Boolean(lousa.diagrama_mermaid?.trim());
  const temCodigo = Boolean(lousa.codigo?.trim());
  const ehRedes = materiaId === "redes_de_computadores_1";
  const ehCSharp =
    materiaId === "modelos_linguagem_3" ||
    (lousa.linguagem_codigo || "").toLowerCase() === "csharp";
  const nomeLinguagem = ehCSharp
    ? "C# (.NET)"
    : ehRedes
    ? "Python"
    : (lousa.linguagem_codigo || "C").toUpperCase();
  const idxSeguro = Math.min(slideIdx, Math.max(0, slidesDeck.length - 1));
  const slideAtual = slidesDeck[idxSeguro] || null;

  const copiarCodigo = async () => {
    const texto = codigoEditavel || lousa.codigo;
    if (!texto) return;
    try {
      await navigator.clipboard.writeText(texto);
      setCodigoCopiado(true);
      setTimeout(() => setCodigoCopiado(false), 1800);
    } catch {
      // ignora
    }
  };

  const rodarCodigoNaLousa = async () => {
    const codigoFonte = (codigoEditavel || lousa.codigo || "").trim();
    if (!codigoFonte || executandoCodigo) return;
    setExecutandoCodigo(true);
    try {
      const res = await api.executarCodigo({
        codigo: codigoFonte,
        linguagem: lousa.linguagem_codigo || "c",
        entrada_stdin: entradaStdin,
      });
      setResultadoExecucao(res);
    } catch (err) {
      setResultadoExecucao({
        sucesso: false,
        linguagem: nomeLinguagem,
        compilador: "erro",
        stdout: "",
        stderr:
          err instanceof Error
            ? err.message
            : "Falha ao comunicar com o compilador local.",
        codigo_saida: -1,
        tempo_ms: 0,
      });
    } finally {
      setExecutandoCodigo(false);
    }
  };

  return (
    <div className="lousa-moldura lousa-superficie flex min-h-0 flex-1 flex-col overflow-hidden rounded-2xl">
      {/* Barra Única Enxuta de Abas + Ações do Google Slides */}
      <div className="flex flex-wrap items-center justify-between gap-2 border-b border-emerald-500/20 bg-slate-950/75 px-4 py-2 text-xs">
        <div className="flex flex-wrap items-center gap-1.5">
          <button
            type="button"
            onClick={() => setAba("slides")}
            className={`inline-flex items-center gap-1.5 rounded-xl px-3.5 py-1.5 font-bold transition ${
              aba === "slides"
                ? "bg-emerald-500 text-slate-950 shadow-sm"
                : "text-slate-300 hover:bg-slate-800/70"
            }`}
          >
            <Presentation className="h-4 w-4" />
            Slides da Aula ({slidesDeck.length})
          </button>

          <button
            type="button"
            onClick={() => setAba("diagrama")}
            className={`inline-flex items-center gap-1.5 rounded-xl px-3 py-1.5 font-semibold transition ${
              aba === "diagrama"
                ? "bg-sky-400 text-slate-950 shadow-sm"
                : "text-sky-200 hover:bg-sky-500/15"
            }`}
          >
            <GitBranch className="h-4 w-4" />
            Simulador & Diagrama
          </button>

          {temCodigo && (
            <button
              type="button"
              onClick={() => setAba("codigo")}
              className={`inline-flex items-center gap-1.5 rounded-xl px-3 py-1.5 font-semibold transition ${
                aba === "codigo"
                  ? "bg-amber-400 text-slate-950 shadow-sm"
                  : "text-amber-200 hover:bg-amber-500/15"
              }`}
            >
              <Code2 className="h-4 w-4" />
              {ehRedes ? "Script Python" : `Código em ${nomeLinguagem}`}
            </button>
          )}

          <button
            type="button"
            onClick={() => setAba("apostila")}
            className={`inline-flex items-center gap-1.5 rounded-xl px-3 py-1.5 font-semibold transition ${
              aba === "apostila"
                ? "bg-slate-700 text-white"
                : "text-slate-300 hover:bg-slate-800/60"
            }`}
          >
            <BookOpen className="h-4 w-4" />
            Resumo Escrito
          </button>

          <button
            type="button"
            onClick={() => setAba("simulado")}
            className={`inline-flex items-center gap-1.5 rounded-xl px-3.5 py-1.5 font-bold transition ${
              aba === "simulado"
                ? "bg-violet-400 text-slate-950 shadow-sm"
                : "border border-violet-500/40 bg-violet-500/15 text-violet-200 hover:bg-violet-500/25"
            }`}
          >
            <Award className="h-4 w-4" />
            Simulado 20 Questões (A–E)
          </button>
        </div>

        {/* Botões do Slide: Abrir no Google Slides / PDF / Ampliar */}
        {aba === "slides" && slideAtual && (
          <div className="flex flex-wrap items-center gap-1.5">
            <input
              ref={fileInputRef}
              type="file"
              accept="application/pdf"
              onChange={(e) => void handleUploadPdf(e)}
              className="hidden"
            />
            {slideAtual.google_slides_url && (
              <a
                href={slideAtual.google_slides_url}
                target="_blank"
                rel="noreferrer"
                className="inline-flex items-center gap-1.5 rounded-xl border border-amber-400/50 bg-amber-500/20 px-3 py-1.5 text-xs font-bold text-amber-200 transition hover:bg-amber-500/30"
                title="Abrir e editar esta apresentação diretamente no Google Slides"
              >
                <ExternalLink className="h-3.5 w-3.5" />
                Abrir no Google Slides
              </a>
            )}

            <a
              href={slideAtual.pdf_url}
              target="_blank"
              rel="noreferrer"
              className="inline-flex items-center gap-1 rounded-xl border border-slate-700 bg-slate-900 px-2.5 py-1.5 text-xs font-semibold text-sky-300 hover:border-sky-400/50"
            >
              <FileDown className="h-3.5 w-3.5" />
              PDF dos Slides
            </a>

            <button
              type="button"
              disabled={importandoPdf}
              onClick={() => fileInputRef.current?.click()}
              className="inline-flex items-center gap-1 rounded-xl border border-slate-700 bg-slate-900 px-2.5 py-1.5 text-xs font-medium text-slate-300 hover:border-emerald-400/50"
              title="Importar outro PDF de slides"
            >
              {importandoPdf ? (
                <Loader2 className="h-3.5 w-3.5 animate-spin text-emerald-400" />
              ) : (
                <FileUp className="h-3.5 w-3.5 text-emerald-400" />
              )}
              <span className="hidden sm:inline">Importar PDF</span>
            </button>

            <button
              type="button"
              onClick={() => setZoomAberto(true)}
              className="inline-flex items-center gap-1 rounded-xl bg-emerald-500/20 px-2.5 py-1.5 text-xs font-bold text-emerald-200 ring-1 ring-emerald-400/40 hover:bg-emerald-500/30"
            >
              <Maximize2 className="h-3.5 w-3.5" />
              Zoom
            </button>
          </div>
        )}
      </div>

      {/* ÁREA PRINCIPAL DA LOUSA — O SLIDE OCUPA TODO O ESPAÇO! */}
      <div className="flex min-h-0 flex-1 flex-col overflow-y-auto p-3 sm:p-4">
        {aba === "slides" && (
          <>
            {carregandoSlides ? (
              <div className="flex flex-1 flex-col items-center justify-center rounded-2xl border border-slate-800 bg-slate-950/80 p-10 text-slate-300">
                <Loader2 className="mb-3 h-9 w-9 animate-spin text-emerald-400" />
                <p className="text-sm font-semibold">
                  Carregando apresentação de slides...
                </p>
              </div>
            ) : slideAtual ? (
              <div className="flex min-h-0 flex-1 flex-col justify-between gap-2.5">
                {/* PALCO DO SLIDE EM TAMANHO GRANDE (ESTILO PROF. LUIZ / GOOGLE SLIDES) */}
                <div className="relative flex min-h-0 flex-1 items-center justify-center overflow-hidden rounded-2xl border border-slate-800 bg-[#060c14] p-1.5 sm:p-2 shadow-2xl">
                  <button
                    type="button"
                    disabled={idxSeguro <= 0}
                    onClick={() => setSlideIdx((i) => Math.max(0, i - 1))}
                    className="absolute left-3 z-10 flex h-11 w-11 items-center justify-center rounded-full border border-slate-700 bg-slate-950/85 text-white shadow-xl backdrop-blur transition hover:border-emerald-400 hover:bg-emerald-500 hover:text-slate-950 disabled:opacity-20"
                    title="Slide Anterior (←)"
                  >
                    <ChevronLeft className="h-6 w-6" />
                  </button>

                  <img
                    src={slideAtual.imagem_url}
                    alt={slideAtual.titulo}
                    onClick={() => setZoomAberto(true)}
                    className="max-h-full w-full cursor-zoom-in rounded-xl bg-white object-contain shadow-2xl"
                    style={{ aspectRatio: "16 / 9" }}
                  />

                  <button
                    type="button"
                    disabled={idxSeguro >= slidesDeck.length - 1}
                    onClick={() =>
                      setSlideIdx((i) =>
                        Math.min(slidesDeck.length - 1, i + 1)
                      )
                    }
                    className="absolute right-3 z-10 flex h-11 w-11 items-center justify-center rounded-full border border-slate-700 bg-slate-950/85 text-white shadow-xl backdrop-blur transition hover:border-emerald-400 hover:bg-emerald-500 hover:text-slate-950 disabled:opacity-20"
                    title="Próximo Slide (→)"
                  >
                    <ChevronRight className="h-6 w-6" />
                  </button>
                </div>

                {/* BARRA INFERIOR COMPACTA: Fala do Professor + Miniaturas dos Slides */}
                <div className="flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-slate-800/90 bg-slate-950/90 px-4 py-2.5">
                  <div className="flex min-w-0 flex-1 items-center gap-2.5">
                    <span className="inline-flex shrink-0 items-center gap-1 rounded-lg bg-emerald-500 px-2.5 py-1 font-mono text-xs font-extrabold text-slate-950">
                      <Play className="h-3 w-3" />
                      {idxSeguro + 1} / {slidesDeck.length}
                    </span>
                    <p className="truncate text-xs font-medium text-slate-200 sm:text-sm">
                      <strong className="text-emerald-300">
                        {slideAtual.titulo}:
                      </strong>{" "}
                      {slideAtual.resumo_texto ||
                        "Use as setas ← e → do teclado para navegar pelos slides."}
                    </p>
                  </div>

                  {/* Pílulas Rápidas de Paginação */}
                  <div className="flex items-center gap-1 overflow-x-auto">
                    {slidesDeck.map((s, idx) => (
                      <button
                        key={s.numero}
                        type="button"
                        onClick={() => setSlideIdx(idx)}
                        title={`Slide ${s.numero}: ${s.titulo}`}
                        className={`h-7 min-w-[28px] rounded-lg px-2 font-mono text-xs font-bold transition ${
                          idx === idxSeguro
                            ? "bg-emerald-500 text-slate-950 shadow-sm"
                            : "bg-slate-900 text-slate-400 hover:bg-slate-800 hover:text-white"
                        }`}
                      >
                        {s.numero}
                      </button>
                    ))}
                  </div>
                </div>
              </div>
            ) : (
              <div className="flex flex-1 items-center justify-center text-sm text-slate-400">
                Nenhum slide encontrado para este módulo.
              </div>
            )}
          </>
        )}

        {aba === "diagrama" && (
          <div className="space-y-5">
            <IlustracoesDidaticas
              materiaId={materiaId}
              moduloId={moduloId}
              tituloLousa={lousa.titulo}
            />
            {temDiagrama && <DiagramaMermaid codigo={lousa.diagrama_mermaid} />}
          </div>
        )}

        {aba === "codigo" && temCodigo && (
          <div className="space-y-4">
            <div className="rounded-2xl border border-amber-500/35 bg-slate-950/95 shadow-xl">
              <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-800 px-5 py-3">
                <div className="flex items-center gap-2">
                  <Layers className="h-4 w-4 text-amber-400" />
                  <span className="text-xs font-bold uppercase tracking-wider text-amber-300">
                    Laboratório Interativo de Código ({nomeLinguagem}) — Editável
                  </span>
                </div>

                <div className="flex flex-wrap items-center gap-2">
                  {codigoEditavel !== lousa.codigo && (
                    <button
                      type="button"
                      onClick={() => {
                        setCodigoEditavel(lousa.codigo);
                        setResultadoExecucao(null);
                      }}
                      className="inline-flex items-center gap-1.5 rounded-xl border border-slate-700 bg-slate-900 px-3 py-1.5 text-xs font-semibold text-slate-300 hover:border-amber-400/50 hover:text-amber-200"
                    >
                      <RotateCcw className="h-3.5 w-3.5" />
                      Restaurar Original
                    </button>
                  )}

                  <button
                    type="button"
                    onClick={copiarCodigo}
                    className="inline-flex items-center gap-1.5 rounded-xl border border-slate-700 bg-slate-900 px-3 py-1.5 text-xs font-semibold text-slate-200 hover:border-amber-400/50"
                  >
                    {codigoCopiado ? (
                      <Check className="h-3.5 w-3.5 text-emerald-400" />
                    ) : (
                      <Copy className="h-3.5 w-3.5" />
                    )}
                    {codigoCopiado ? "Copiado!" : "Copiar Código"}
                  </button>

                  <button
                    type="button"
                    disabled={executandoCodigo}
                    onClick={() => void rodarCodigoNaLousa()}
                    className="inline-flex items-center gap-1.5 rounded-xl bg-emerald-500 px-4 py-1.5 text-xs font-extrabold text-slate-950 shadow-md transition hover:bg-emerald-400 disabled:opacity-50"
                  >
                    {executandoCodigo ? (
                      <Loader2 className="h-3.5 w-3.5 animate-spin" />
                    ) : (
                      <Play className="h-3.5 w-3.5" />
                    )}
                    {executandoCodigo
                      ? "Compilando e Executando..."
                      : `Compilar e Executar (${nomeLinguagem})`}
                  </button>
                </div>
              </div>

              <textarea
                value={codigoEditavel}
                onChange={(e) => setCodigoEditavel(e.target.value)}
                spellCheck={false}
                rows={Math.min(26, Math.max(12, codigoEditavel.split("\n").length + 2))}
                className="w-full resize-y bg-[#050b13] p-5 font-mono text-sm leading-relaxed text-emerald-200 focus:outline-none"
              />

              {/* Entrada Padrão (stdin) opcional */}
              <div className="flex flex-wrap items-center gap-3 border-t border-slate-800/90 bg-slate-900/60 px-5 py-2.5">
                <span className="text-[11px] font-bold uppercase tracking-wider text-slate-400">
                  Entrada Padrão (stdin opcional para scanf / Console.ReadLine):
                </span>
                <input
                  type="text"
                  value={entradaStdin}
                  onChange={(e) => setEntradaStdin(e.target.value)}
                  placeholder="Ex: 7 8 (separe múltiplas linhas por quebra ou espaço)"
                  className="min-w-[260px] flex-1 rounded-lg border border-slate-700 bg-slate-950 px-3 py-1 font-mono text-xs text-slate-100 placeholder:text-slate-500 focus:border-emerald-500 focus:outline-none"
                />
              </div>
            </div>

            {/* Terminal de Saída Real */}
            {resultadoExecucao && (
              <div
                className={`overflow-hidden rounded-2xl border shadow-xl ${
                  resultadoExecucao.sucesso
                    ? "border-emerald-500/45 bg-[#040a11]"
                    : "border-rose-500/45 bg-[#0d0609]"
                }`}
              >
                <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-800 bg-slate-900/90 px-4 py-2.5">
                  <div className="flex items-center gap-2">
                    <Terminal
                      className={`h-4 w-4 ${
                        resultadoExecucao.sucesso
                          ? "text-emerald-400"
                          : "text-rose-400"
                      }`}
                    />
                    <span className="text-xs font-bold text-slate-100">
                      Terminal de Saída · {resultadoExecucao.linguagem}
                    </span>
                    <span
                      className={`rounded-md px-2 py-0.5 font-mono text-[11px] font-bold ${
                        resultadoExecucao.sucesso
                          ? "bg-emerald-500/20 text-emerald-300"
                          : "bg-rose-500/20 text-rose-300"
                      }`}
                    >
                      {resultadoExecucao.sucesso
                        ? `Exit 0 (${resultadoExecucao.tempo_ms} ms)`
                        : `Erro (Exit ${resultadoExecucao.codigo_saida})`}
                    </span>
                  </div>
                  <button
                    type="button"
                    onClick={() => setResultadoExecucao(null)}
                    className="text-xs text-slate-400 hover:text-white"
                  >
                    Limpar Terminal
                  </button>
                </div>

                <div className="space-y-2 p-4 font-mono text-xs leading-relaxed sm:text-sm">
                  {resultadoExecucao.stdout ? (
                    <pre className="whitespace-pre-wrap text-emerald-200">
                      {resultadoExecucao.stdout}
                    </pre>
                  ) : (
                    !resultadoExecucao.stderr && (
                      <p className="italic text-slate-400">
                        (Programa finalizado com sucesso sem saída de texto no console)
                      </p>
                    )
                  )}
                  {resultadoExecucao.stderr && (
                    <pre className="whitespace-pre-wrap rounded-lg border border-rose-500/30 bg-rose-950/30 p-3 text-rose-200">
                      {resultadoExecucao.stderr}
                    </pre>
                  )}
                </div>
              </div>
            )}
          </div>
        )}

        {aba === "apostila" && (
          <div className="rounded-2xl border border-slate-800 bg-slate-950/90 p-6 sm:p-8 shadow-xl">
            <div className="mb-4 flex flex-wrap items-center justify-between gap-2 border-b border-slate-800 pb-4">
              <span className="text-xs font-bold uppercase tracking-wider text-emerald-300">
                Resumo Escrito Completo do Módulo
              </span>
              {onAbrirExportarPDF && (
                <button
                  type="button"
                  onClick={onAbrirExportarPDF}
                  className="inline-flex items-center gap-1.5 rounded-xl bg-emerald-500 px-3.5 py-1.5 text-xs font-bold text-slate-950 hover:bg-emerald-400"
                >
                  <FileDown className="h-3.5 w-3.5" />
                  Baixar Apostila em PDF
                </button>
              )}
            </div>
            <div className="lousa-markdown text-base leading-relaxed">
              <ReactMarkdown
                remarkPlugins={[remarkGfm, remarkMath]}
                rehypePlugins={[rehypeKatex]}
              >
                {lousa.markdown}
              </ReactMarkdown>
            </div>
          </div>
        )}

        {aba === "simulado" && (
          <SimuladoPainel
            materiaId={materiaId}
            onRegistrarResposta={onResponderQuiz}
            onPerguntarAoProfessor={onPerguntarAoProfessor}
          />
        )}
      </div>

      {/* Modal Lightbox de Tela Cheia Absoluta do Slide */}
      {zoomAberto && slideAtual && (
        <div
          onClick={() => setZoomAberto(false)}
          className="fixed inset-0 z-50 flex flex-col items-center justify-center bg-slate-950/95 p-3 backdrop-blur-md"
        >
          <div
            onClick={(e) => e.stopPropagation()}
            className="mb-2 flex w-full max-w-7xl items-center justify-between rounded-xl border border-slate-800 bg-slate-900 px-4 py-2"
          >
            <span className="text-sm font-bold text-emerald-300">
              Slide {idxSeguro + 1} de {slidesDeck.length} · {slideAtual.titulo}
            </span>
            <div className="flex items-center gap-2">
              <button
                type="button"
                disabled={idxSeguro <= 0}
                onClick={() => setSlideIdx((i) => Math.max(0, i - 1))}
                className="rounded-lg border border-slate-700 bg-slate-800 px-3 py-1 text-xs font-bold text-white disabled:opacity-35"
              >
                ◀ Anterior
              </button>
              <button
                type="button"
                disabled={idxSeguro >= slidesDeck.length - 1}
                onClick={() =>
                  setSlideIdx((i) => Math.min(slidesDeck.length - 1, i + 1))
                }
                className="rounded-lg bg-emerald-500 px-3 py-1 text-xs font-bold text-slate-950 disabled:opacity-35"
              >
                Próximo ▶
              </button>
              <button
                type="button"
                onClick={() => setZoomAberto(false)}
                className="rounded-lg p-1 text-slate-400 hover:bg-slate-800 hover:text-white"
              >
                <X className="h-5 w-5" />
              </button>
            </div>
          </div>
          <img
            src={slideAtual.imagem_url}
            alt={slideAtual.titulo}
            onClick={(e) => e.stopPropagation()}
            className="max-h-[88vh] max-w-7xl rounded-xl bg-white object-contain shadow-2xl"
          />
        </div>
      )}
    </div>
  );
}
