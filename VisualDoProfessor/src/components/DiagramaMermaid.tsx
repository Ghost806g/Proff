import { useEffect, useId, useState } from "react";
import mermaid from "mermaid";
import { Check, Copy, AlertTriangle } from "lucide-react";

let mermaidInicializado = false;

function garantirMermaidInicializado() {
  if (mermaidInicializado) return;
  mermaid.initialize({
    startOnLoad: false,
    securityLevel: "strict",
    theme: "dark",
    themeVariables: {
      primaryColor: "#064e3b",
      primaryTextColor: "#ecfdf5",
      primaryBorderColor: "#10b981",
      lineColor: "#38bdf8",
      secondaryColor: "#0f172a",
      tertiaryColor: "#1e293b",
      fontFamily: "ui-sans-serif, system-ui, sans-serif",
    },
  });
  mermaidInicializado = true;
}

function limparCodigoMermaid(codigo: string): string {
  return codigo
    .trim()
    .replace(/^```(?:mermaid)?\s*/i, "")
    .replace(/\s*```$/i, "")
    .trim();
}

interface DiagramaMermaidProps {
  codigo: string;
}

export function DiagramaMermaid({ codigo }: DiagramaMermaidProps) {
  const uid = useId().replace(/[:]/g, "_");
  const [svg, setSvg] = useState<string>("");
  const [erro, setErro] = useState<string>("");
  const [copiado, setCopiado] = useState(false);

  const codigoLimpo = limparCodigoMermaid(codigo);

  useEffect(() => {
    let cancelado = false;
    if (!codigoLimpo) {
      setSvg("");
      setErro("");
      return;
    }

    garantirMermaidInicializado();
    const renderId = `mermaid_lousa_${uid}_${Date.now()}`;

    mermaid
      .render(renderId, codigoLimpo)
      .then((res) => {
        if (!cancelado) {
          setSvg(res.svg);
          setErro("");
        }
      })
      .catch((err) => {
        if (!cancelado) {
          setSvg("");
          setErro(err instanceof Error ? err.message : "Erro de sintaxe Mermaid");
        }
      });

    return () => {
      cancelado = true;
    };
  }, [codigoLimpo, uid]);

  if (!codigoLimpo) return null;

  const copiar = async () => {
    try {
      await navigator.clipboard.writeText(codigoLimpo);
      setCopiado(true);
      setTimeout(() => setCopiado(false), 1800);
    } catch {
      // ignora erro de clipboard
    }
  };

  return (
    <div className="rounded-xl border border-emerald-500/25 bg-slate-950/60 p-3">
      <div className="mb-2 flex items-center justify-between">
        <span className="text-xs font-semibold uppercase tracking-wider text-emerald-300/90">
          Esquema Visual na Lousa
        </span>
        <button
          type="button"
          onClick={copiar}
          className="inline-flex items-center gap-1 rounded-lg border border-slate-700 bg-slate-900 px-2 py-1 text-xs text-slate-300 hover:border-emerald-500/50 hover:text-emerald-300"
        >
          {copiado ? <Check className="h-3.5 w-3.5" /> : <Copy className="h-3.5 w-3.5" />}
          {copiado ? "Copiado" : "Copiar Mermaid"}
        </button>
      </div>

      {erro ? (
        <div className="space-y-2 rounded-lg border border-amber-500/30 bg-amber-950/30 p-3 text-xs text-amber-200">
          <div className="flex items-center gap-1.5 font-medium">
            <AlertTriangle className="h-4 w-4 text-amber-400" />
            <span>Não foi possível desenhar este diagrama automaticamente; exibindo código-fonte:</span>
          </div>
          <pre className="overflow-x-auto rounded bg-slate-950/80 p-2 text-slate-300">
            <code>{codigoLimpo}</code>
          </pre>
        </div>
      ) : (
        <div
          className="flex justify-center overflow-x-auto py-2 [&_svg]:max-w-full"
          dangerouslySetInnerHTML={{ __html: svg }}
        />
      )}
    </div>
  );
}

