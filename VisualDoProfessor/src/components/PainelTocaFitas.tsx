import { useEffect, useState } from "react";
import { Cpu, Disc3, KeyRound, Save, Wifi, WifiOff, X } from "lucide-react";

import { api } from "../services/api";
import type {
  ConfigPayloadCompleto,
  FitaNuvemId,
  ModoCerebro,
} from "../types/professor";

interface PainelTocaFitasProps {
  aberto: boolean;
  estadoInicial: ConfigPayloadCompleto | null;
  onFechar: () => void;
  onAtualizado: (novo: ConfigPayloadCompleto) => void;
}

const SUGESTOES_MODELOS_NUVEM: Record<FitaNuvemId, string[]> = {
  gemini: ["gemini-4-hydrogen", "gemini-4-argon", "gemini-3.5-flash-lite"],
  openrouter: [
    "deepseek/deepseek-chat",
    "google/gemini-4-hydrogen",
    "anthropic/claude-sonnet-4",
    "qwen/qwen-2.5-72b-instruct",
  ],
  openai: ["gpt-4o-mini", "gpt-4o", "o3-mini"],
  groq: ["llama-3.3-70b-versatile", "qwen-qwq-32b", "mixtral-8x7b-32768"],
  claude: ["claude-sonnet-4-20250514", "claude-3-5-haiku-latest"],
};

export function PainelTocaFitas({
  aberto,
  estadoInicial,
  onFechar,
  onAtualizado,
}: PainelTocaFitasProps) {
  const [modo, setModo] = useState<ModoCerebro>("hybrid");
  const [ollamaUrl, setOllamaUrl] = useState("http://127.0.0.1:11434");
  const [ollamaChat, setOllamaChat] = useState("auto");
  const [ollamaEmbed, setOllamaEmbed] = useState("bge-m3");
  const [cloudTape, setCloudTape] = useState<FitaNuvemId>("gemini");

  const [modelosNuvem, setModelosNuvem] = useState<Record<FitaNuvemId, string>>({
    gemini: "gemini-4-hydrogen",
    openrouter: "deepseek/deepseek-chat",
    openai: "gpt-4o-mini",
    groq: "llama-3.3-70b-versatile",
    claude: "claude-sonnet-4-20250514",
  });
  const [chavesNuvem, setChavesNuvem] = useState<Record<FitaNuvemId, string>>({
    gemini: "",
    openrouter: "",
    openai: "",
    groq: "",
    claude: "",
  });

  const [salvando, setSalvando] = useState(false);
  const [mensagem, setMensagem] = useState("");

  useEffect(() => {
    if (!estadoInicial) return;
    const c = estadoInicial.config;
    setModo(c.brain_mode);
    setOllamaUrl(c.ollama_base_url);
    setOllamaChat(c.ollama_chat_model);
    setOllamaEmbed(c.ollama_embed_model);
    setCloudTape(c.cloud_tape);
    setModelosNuvem({
      gemini: c.gemini_model,
      openrouter: c.openrouter_model,
      openai: c.openai_model,
      groq: c.groq_model,
      claude: c.claude_model,
    });
    setChavesNuvem({
      gemini: "",
      openrouter: "",
      openai: "",
      groq: "",
      claude: "",
    });
    setMensagem("");
  }, [estadoInicial, aberto]);

  if (!aberto) return null;

  const status = estadoInicial?.status_toca_fitas;
  const config = estadoInicial?.config;

  const mascaraPorFita: Record<FitaNuvemId, { ok: boolean; mask: string }> = {
    gemini: {
      ok: Boolean(config?.gemini_configurada),
      mask: config?.gemini_api_key_mascara || "",
    },
    openrouter: {
      ok: Boolean(config?.openrouter_configurada),
      mask: config?.openrouter_api_key_mascara || "",
    },
    openai: {
      ok: Boolean(config?.openai_configurada),
      mask: config?.openai_api_key_mascara || "",
    },
    groq: {
      ok: Boolean(config?.groq_configurada),
      mask: config?.groq_api_key_mascara || "",
    },
    claude: {
      ok: Boolean(config?.claude_configurada),
      mask: config?.claude_api_key_mascara || "",
    },
  };

  const salvar = async (e: React.FormEvent) => {
    e.preventDefault();
    setSalvando(true);
    setMensagem("");
    try {
      const payload: Record<string, unknown> = {
        brain_mode: modo,
        ollama_base_url: ollamaUrl.trim(),
        ollama_chat_model: ollamaChat.trim() || "auto",
        ollama_embed_model: ollamaEmbed.trim() || "bge-m3",
        cloud_tape: cloudTape,
        gemini_model: modelosNuvem.gemini,
        openrouter_model: modelosNuvem.openrouter,
        openai_model: modelosNuvem.openai,
        groq_model: modelosNuvem.groq,
        claude_model: modelosNuvem.claude,
      };
      if (chavesNuvem.gemini.trim()) payload.gemini_api_key = chavesNuvem.gemini.trim();
      if (chavesNuvem.openrouter.trim()) payload.openrouter_api_key = chavesNuvem.openrouter.trim();
      if (chavesNuvem.openai.trim()) payload.openai_api_key = chavesNuvem.openai.trim();
      if (chavesNuvem.groq.trim()) payload.groq_api_key = chavesNuvem.groq.trim();
      if (chavesNuvem.claude.trim()) payload.claude_api_key = chavesNuvem.claude.trim();

      const atualizado = await api.atualizarConfigCerebro(payload);
      onAtualizado(atualizado);
      setMensagem("Fita encaixada e salva com sucesso!");
    } catch (err) {
      setMensagem(err instanceof Error ? err.message : "Falha ao salvar configuração.");
    } finally {
      setSalvando(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/80 p-4 backdrop-blur-sm">
      <div className="flex max-h-[90vh] w-full max-w-3xl flex-col overflow-hidden rounded-2xl border border-slate-700 bg-slate-900 shadow-2xl">
        {/* Cabeçalho */}
        <div className="flex items-center justify-between border-b border-slate-800 px-5 py-4">
          <div className="flex items-center gap-2.5">
            <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-emerald-500/20 text-emerald-300">
              <Disc3 className="h-5 w-5" />
            </div>
            <div>
              <h2 className="text-base font-bold text-slate-100">
                Toca-Fitas do Cérebro (IA Híbrida)
              </h2>
              <p className="text-xs text-slate-400">
                Metade local com Ollama + metade nuvem intercambiável por fita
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

        <form onSubmit={salvar} className="space-y-5 overflow-y-auto p-5 text-sm">
          {/* Modo do Roteador */}
          <div>
            <label className="mb-2 block text-xs font-semibold uppercase tracking-wider text-slate-400">
              Modo de Operação do Cérebro
            </label>
            <div className="grid grid-cols-1 gap-2 sm:grid-cols-3">
              {[
                {
                  id: "hybrid" as ModoCerebro,
                  titulo: "Híbrido (Recomendado)",
                  desc: "Leve no Ollama + Profundo na Nuvem",
                },
                {
                  id: "local" as ModoCerebro,
                  titulo: "100% Local (Offline)",
                  desc: "Só Ollama + Biblioteca/Kiwix local",
                },
                {
                  id: "cloud" as ModoCerebro,
                  titulo: "Só Nuvem",
                  desc: "Prioriza sempre a fita nuvem ativa",
                },
              ].map((item) => (
                <button
                  key={item.id}
                  type="button"
                  onClick={() => setModo(item.id)}
                  className={`rounded-xl border p-3 text-left transition ${
                    modo === item.id
                      ? "border-emerald-500 bg-emerald-500/15 text-emerald-100"
                      : "border-slate-800 bg-slate-950/60 text-slate-300 hover:border-slate-700"
                  }`}
                >
                  <p className="font-semibold">{item.titulo}</p>
                  <p className="mt-0.5 text-[11px] text-slate-400">{item.desc}</p>
                </button>
              ))}
            </div>
          </div>

          <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
            {/* Deck A: Ollama Local */}
            <div className="space-y-3 rounded-xl border border-slate-800 bg-slate-950/60 p-4">
              <div className="flex items-center justify-between">
                <span className="inline-flex items-center gap-1.5 font-semibold text-slate-100">
                  <Cpu className="h-4 w-4 text-emerald-400" />
                  Deck A · Ollama Local
                </span>
                {status?.deck_local.online ? (
                  <span className="inline-flex items-center gap-1 rounded-full bg-emerald-500/20 px-2 py-0.5 text-[11px] font-medium text-emerald-300">
                    <Wifi className="h-3 w-3" /> Online
                  </span>
                ) : (
                  <span className="inline-flex items-center gap-1 rounded-full bg-rose-500/15 px-2 py-0.5 text-[11px] font-medium text-rose-300">
                    <WifiOff className="h-3 w-3" /> Offline
                  </span>
                )}
              </div>

              <div>
                <label className="mb-1 block text-xs text-slate-400">URL do Ollama</label>
                <input
                  type="text"
                  value={ollamaUrl}
                  onChange={(e) => setOllamaUrl(e.target.value)}
                  className="w-full rounded-lg border border-slate-700 bg-slate-900 px-3 py-1.5 text-xs text-slate-100"
                />
              </div>

              <div>
                <label className="mb-1 block text-xs text-slate-400">
                  Modelo de Chat Local
                </label>
                <select
                  value={ollamaChat}
                  onChange={(e) => setOllamaChat(e.target.value)}
                  className="w-full rounded-lg border border-slate-700 bg-slate-900 px-3 py-1.5 text-xs text-slate-100"
                >
                  <option value="auto">
                    Auto (detectar melhor modelo ~12GB{status?.deck_local.chat_selecionado ? `: ${status.deck_local.chat_selecionado}` : ""})
                  </option>
                  {(status?.deck_local.modelos || []).map((m) => (
                    <option key={m.name} value={m.name}>
                      {m.name} ({m.size_gb} GB)
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label className="mb-1 block text-xs text-slate-400">
                  Modelo de Embeddings (RAG)
                </label>
                <input
                  type="text"
                  value={ollamaEmbed}
                  onChange={(e) => setOllamaEmbed(e.target.value)}
                  placeholder="bge-m3 ou nomic-embed-text"
                  className="w-full rounded-lg border border-slate-700 bg-slate-900 px-3 py-1.5 text-xs text-slate-100"
                />
                {status?.deck_local.embed_selecionado && (
                  <p className="mt-1 text-[11px] text-emerald-300">
                    Detectado: {status.deck_local.embed_selecionado}
                  </p>
                )}
              </div>
            </div>

            {/* Deck B: Fita Nuvem */}
            <div className="space-y-3 rounded-xl border border-slate-800 bg-slate-950/60 p-4">
              <div className="flex items-center justify-between">
                <span className="inline-flex items-center gap-1.5 font-semibold text-slate-100">
                  <KeyRound className="h-4 w-4 text-sky-400" />
                  Deck B · Fita Nuvem
                </span>
                <span className="text-[11px] text-slate-400">
                  {mascaraPorFita[cloudTape].ok
                    ? `Chave salva (${mascaraPorFita[cloudTape].mask})`
                    : "Sem chave configurada"}
                </span>
              </div>

              <div className="flex flex-wrap gap-1.5">
                {(status?.deck_nuvem || [
                  { id: "gemini", nome: "Gemini", configurada: false },
                  { id: "openrouter", nome: "OpenRouter", configurada: false },
                  { id: "openai", nome: "OpenAI", configurada: false },
                  { id: "groq", nome: "Groq", configurada: false },
                  { id: "claude", nome: "Claude", configurada: false },
                ]).map((fita) => (
                  <button
                    key={fita.id}
                    type="button"
                    onClick={() => setCloudTape(fita.id as FitaNuvemId)}
                    className={`rounded-lg border px-2.5 py-1 text-xs font-medium transition ${
                      cloudTape === fita.id
                        ? "border-sky-400 bg-sky-500/20 text-sky-200"
                        : "border-slate-700 bg-slate-900 text-slate-300 hover:border-slate-600"
                    }`}
                  >
                    {fita.nome}
                    {fita.configurada ? " ●" : ""}
                  </button>
                ))}
              </div>

              <div>
                <label className="mb-1 block text-xs text-slate-400">
                  Modelo da fita ({cloudTape})
                </label>
                <input
                  type="text"
                  list={`modelos-${cloudTape}`}
                  value={modelosNuvem[cloudTape]}
                  onChange={(e) =>
                    setModelosNuvem((prev) => ({
                      ...prev,
                      [cloudTape]: e.target.value,
                    }))
                  }
                  className="w-full rounded-lg border border-slate-700 bg-slate-900 px-3 py-1.5 text-xs text-slate-100"
                />
                <datalist id={`modelos-${cloudTape}`}>
                  {SUGESTOES_MODELOS_NUVEM[cloudTape].map((m) => (
                    <option key={m} value={m} />
                  ))}
                </datalist>
              </div>

              <div>
                <label className="mb-1 block text-xs text-slate-400">
                  API Key ({cloudTape})
                </label>
                <input
                  type="password"
                  value={chavesNuvem[cloudTape]}
                  onChange={(e) =>
                    setChavesNuvem((prev) => ({
                      ...prev,
                      [cloudTape]: e.target.value,
                    }))
                  }
                  placeholder={
                    mascaraPorFita[cloudTape].ok
                      ? `Salva (${mascaraPorFita[cloudTape].mask}) — digite só para trocar`
                      : "Cole aqui sua API Key..."
                  }
                  className="w-full rounded-lg border border-slate-700 bg-slate-900 px-3 py-1.5 text-xs text-slate-100 placeholder:text-slate-500"
                />
              </div>
            </div>
          </div>

          {mensagem && (
            <div className="rounded-xl border border-emerald-500/30 bg-emerald-500/10 px-3.5 py-2 text-xs text-emerald-200">
              {mensagem}
            </div>
          )}

          <div className="flex items-center justify-end gap-2 border-t border-slate-800 pt-3">
            <button
              type="button"
              onClick={onFechar}
              className="rounded-xl border border-slate-700 px-4 py-2 text-xs font-medium text-slate-300 hover:bg-slate-800"
            >
              Fechar
            </button>
            <button
              type="submit"
              disabled={salvando}
              className="inline-flex items-center gap-1.5 rounded-xl bg-emerald-500 px-4 py-2 text-xs font-semibold text-slate-950 hover:bg-emerald-400 disabled:opacity-50"
            >
              <Save className="h-4 w-4" />
              {salvando ? "Salvando..." : "Salvar e Encaixar Fita"}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
