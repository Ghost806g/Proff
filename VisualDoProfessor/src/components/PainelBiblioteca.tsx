import { useEffect, useState } from "react";
import {
  BookOpen,
  ExternalLink,
  HardDrive,
  RefreshCw,
  Search,
  X,
} from "lucide-react";

import { api } from "../services/api";
import type {
  Materia,
  ResultadoBuscaBiblioteca,
  StatusPlugin,
} from "../types/professor";

interface PainelBibliotecaProps {
  aberto: boolean;
  materiaAtiva: Materia | null;
  onFechar: () => void;
}

export function PainelBiblioteca({
  aberto,
  materiaAtiva,
  onFechar,
}: PainelBibliotecaProps) {
  const [plugins, setPlugins] = useState<StatusPlugin[]>([]);
  const [arquivosZim, setArquivosZim] = useState<string[]>([]);
  const [pastaZim, setPastaZim] = useState("");
  const [query, setQuery] = useState("");
  const [resultados, setResultados] = useState<ResultadoBuscaBiblioteca[]>([]);
  const [buscando, setBuscando] = useState(false);
  const [sincronizando, setSincronizando] = useState(false);
  const [avisoSync, setAvisoSync] = useState("");

  const carregarStatus = async () => {
    try {
      const dados = await api.statusBiblioteca();
      setPlugins(dados.plugins);
      setArquivosZim(dados.arquivos_zim);
      setPastaZim(dados.pasta_zim);
    } catch {
      // ignora em caso de erro temporário
    }
  };

  useEffect(() => {
    if (aberto) {
      void carregarStatus();
      setAvisoSync("");
    }
  }, [aberto]);

  if (!aberto) return null;

  const buscar = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!query.trim()) return;
    setBuscando(true);
    try {
      const res = await api.buscarBiblioteca(query.trim(), materiaAtiva?.id, true);
      setResultados(res);
    } finally {
      setBuscando(false);
    }
  };

  const sincronizar = async () => {
    if (!materiaAtiva || sincronizando) return;
    setSincronizando(true);
    setAvisoSync("");
    try {
      const resp = await api.sincronizarBiblioteca(materiaAtiva.id);
      setPlugins(resp.plugins);
      const s = resp.sincronizado;
      setAvisoSync(
        `Sincronizado para ${materiaAtiva.codigo}: Microsoft Learn (${s.microsoft_learn ?? 0}), IETF RFCs (${s.ietf_rfcs ?? 0}), Wikibooks C (${s.wikibooks_c ?? 0}), StackOverflow (${s.stackoverflow ?? 0}), Wikipédia (${s.wikipedia ?? 0}), GitHub (${s.github ?? 0}), Kiwix (${s.kiwix ?? 0}).`
      );
    } catch (err) {
      setAvisoSync(err instanceof Error ? err.message : "Erro ao sincronizar fontes.");
    } finally {
      setSincronizando(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/80 p-4 backdrop-blur-sm">
      <div className="flex max-h-[90vh] w-full max-w-3xl flex-col overflow-hidden rounded-2xl border border-slate-700 bg-slate-900 shadow-2xl">
        {/* Cabeçalho */}
        <div className="flex items-center justify-between border-b border-slate-800 px-5 py-4">
          <div className="flex items-center gap-2.5">
            <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-cyan-500/20 text-cyan-300">
              <BookOpen className="h-5 w-5" />
            </div>
            <div>
              <h2 className="text-base font-bold text-slate-100">
                Biblioteca de Conhecimento & Plugins
              </h2>
              <p className="text-xs text-slate-400">
                9 Plugins Ativos: Microsoft Learn (.NET) · IETF RFCs (TCP/IP) · Wikibooks ISO C · Stack Overflow · GitHub · Wikipédia · Kiwix (.zim) · Slides HD · Currículo Local
              </p>
            </div>
          </div>
          <button
            type="button"
            onClick={onFechar}
            className="rounded-lg p-1.5 text-slate-400 hover:bg-slate-800 hover:text-slate-100"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        <div className="space-y-4 overflow-y-auto p-5 text-sm">
          {/* Status dos Plugins */}
          <div className="grid grid-cols-1 gap-2.5 sm:grid-cols-2">
            {plugins.map((pl) => (
              <div
                key={pl.id}
                className="rounded-xl border border-slate-800 bg-slate-950/60 p-3"
              >
                <div className="flex items-center justify-between gap-2">
                  <span className="font-semibold text-slate-100">{pl.nome}</span>
                  <span
                    className={`rounded-full px-2 py-0.5 text-[11px] font-medium ${
                      pl.disponivel
                        ? "bg-emerald-500/20 text-emerald-300"
                        : "bg-slate-800 text-slate-400"
                    }`}
                  >
                    {pl.total_documentos} doc(s)
                  </span>
                </div>
                <p className="mt-1 text-xs text-slate-400">{pl.detalhes}</p>
              </div>
            ))}
          </div>

          {/* Sincronização da Matéria Atual */}
          {materiaAtiva && (
            <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-cyan-500/25 bg-cyan-950/20 p-3.5">
              <div>
                <p className="font-semibold text-cyan-200">
                  Pré-carregar fontes de {materiaAtiva.nome}
                </p>
                <p className="text-xs text-slate-400">
                  Baixa READMEs do GitHub ({materiaAtiva.fontes_biblioteca.github_repos.length} repos) e artigos da Wikipédia para cache offline.
                </p>
              </div>
              <button
                type="button"
                disabled={sincronizando}
                onClick={sincronizar}
                className="inline-flex items-center gap-1.5 rounded-xl bg-cyan-500 px-3.5 py-2 text-xs font-semibold text-slate-950 hover:bg-cyan-400 disabled:opacity-50"
              >
                <RefreshCw className={`h-3.5 w-3.5 ${sincronizando ? "animate-spin" : ""}`} />
                {sincronizando ? "Sincronizando..." : "Sincronizar Fontes"}
              </button>
            </div>
          )}

          {avisoSync && (
            <div className="rounded-xl border border-emerald-500/30 bg-emerald-500/10 px-3.5 py-2 text-xs text-emerald-200">
              {avisoSync}
            </div>
          )}

          {/* Buscador direto na Biblioteca */}
          <div>
            <form onSubmit={buscar} className="flex gap-2">
              <input
                type="text"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="Testar busca na Biblioteca (ex: Three-Way Handshake, Big-O, Árvore BST)..."
                className="flex-1 rounded-xl border border-slate-700 bg-slate-950 px-3.5 py-2 text-xs text-slate-100 placeholder:text-slate-500 focus:border-cyan-500 focus:outline-none"
              />
              <button
                type="submit"
                disabled={buscando || !query.trim()}
                className="inline-flex items-center gap-1.5 rounded-xl bg-slate-800 px-3.5 py-2 text-xs font-semibold text-slate-100 hover:bg-slate-700 disabled:opacity-50"
              >
                <Search className="h-3.5 w-3.5" />
                {buscando ? "Buscando..." : "Buscar"}
              </button>
            </form>

            {resultados.length > 0 && (
              <div className="mt-3 space-y-2">
                {resultados.map((res) => (
                  <div
                    key={res.documento.id}
                    className="rounded-xl border border-slate-800 bg-slate-950/70 p-3 text-xs"
                  >
                    <div className="flex items-center justify-between gap-2">
                      <span className="font-semibold text-slate-100">
                        {res.documento.titulo}
                      </span>
                      <span className="rounded bg-slate-800 px-2 py-0.5 text-[10px] uppercase text-cyan-300">
                        {res.documento.fonte} · score {res.score.toFixed(2)}
                      </span>
                    </div>
                    <p className="mt-1 text-slate-300">{res.trecho}</p>
                    {res.documento.url.startsWith("http") && (
                      <a
                        href={res.documento.url}
                        target="_blank"
                        rel="noreferrer"
                        className="mt-1.5 inline-flex items-center gap-1 text-cyan-300 hover:underline"
                      >
                        Abrir fonte <ExternalLink className="h-3 w-3" />
                      </a>
                    )}
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Guia Kiwix Offline */}
          <div className="rounded-xl border border-slate-800 bg-slate-950/50 p-3.5 text-xs text-slate-300">
            <div className="mb-1 flex items-center gap-1.5 font-semibold text-slate-100">
              <HardDrive className="h-4 w-4 text-emerald-400" />
              Wikipédia / Wikibooks 100% Offline com Kiwix (.zim)
            </div>
            <p className="leading-relaxed text-slate-400">
              Coloque arquivos <code className="text-emerald-300">.zim</code> em{" "}
              <code className="text-slate-200">{pastaZim || "Biblioteca/dados/kiwix"}</code> e rode{" "}
              <code className="text-emerald-300">kiwix-serve --port=8888 Biblioteca/dados/kiwix/*.zim</code>.
              Arquivos encontrados agora: <strong>{arquivosZim.length}</strong>.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}

