import { useEffect, useRef, useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import {
  BookMarked,
  Code2,
  ExternalLink,
  GitBranch,
  HelpCircle,
  Lightbulb,
  Send,
  Sparkles,
} from "lucide-react";

import type {
  AcaoRapidaPedagogica,
  FonteCitada,
  MensagemSala,
} from "../types/professor";

interface ChatSalaDeAulaProps {
  mensagens: MensagemSala[];
  enviando: number | boolean;
  materiaId?: string;
  moduloTitulo?: string;
  onEnviar: (texto: string, acaoRapida?: AcaoRapidaPedagogica) => void;
}

export function ChatSalaDeAula({
  mensagens,
  enviando,
  materiaId = "estruturas_de_dados_1",
  moduloTitulo,
  onEnviar,
}: ChatSalaDeAulaProps) {
  const [texto, setTexto] = useState("");
  const [fonteAberta, setFonteAberta] = useState<FonteCitada | null>(null);
  const fimRef = useRef<HTMLDivElement | null>(null);

  const ehRedes = materiaId === "redes_de_computadores_1";
  const ehCSharp = materiaId === "modelos_linguagem_3";

  const acoesRapidas: Array<{
    id: AcaoRapidaPedagogica;
    label: string;
    prompt: string;
    icone: typeof Lightbulb;
  }> = ehCSharp
    ? [
        {
          id: "analogia",
          label: "Explicar fácil",
          prompt: `Me explique de forma direta e didática os conceitos de ${
            moduloTitulo || "C# e .NET"
          } citando os slides do Prof. Antonio Izo Júnior.`,
          icone: Lightbulb,
        },
        {
          id: "exemplo_codigo",
          label: "Código em C#",
          prompt:
            "Mostre e explique linha por linha o código em C# (.NET) deste módulo.",
          icone: Code2,
        },
        {
          id: "desenhar_lousa",
          label: "Parâmetro vs Return",
          prompt:
            "Qual a diferença entre Parâmetro e Argumento e quando usar void ou tipo + return em C#?",
          icone: GitBranch,
        },
        {
          id: "passar_quiz",
          label: "Revisão de Prova",
          prompt: "Quais são os pontos mais cobrados em prova neste módulo de C# e .NET?",
          icone: HelpCircle,
        },
      ]
    : ehRedes
    ? [
        {
          id: "analogia",
          label: "Explicar fácil",
          prompt: `Me explique de forma direta e didática os conceitos de ${
            moduloTitulo || "Sub-redes, Salto e IPv4"
          } citando os slides.`,
          icone: Lightbulb,
        },
        {
          id: "desenhar_lousa",
          label: "Cálculo do Salto",
          prompt:
            "Como calcular o Salto (256 - Octeto Misto), a Rede e o Broadcast no /26 e no Desafio 2 (172.16.40.30 /18)?",
          icone: GitBranch,
        },
        {
          id: "resumo_rapido",
          label: "/24 vs Super-rede /23",
          prompt:
            "Qual a diferença entre uma rede /24 (254 hosts) e a Super-rede CIDR /23 (510 hosts) e quais são as 3 Regras de Ouro?",
          icone: Code2,
        },
        {
          id: "passar_quiz",
          label: "Revisão de Prova",
          prompt: "Quais são os pontos mais cobrados em prova neste módulo?",
          icone: HelpCircle,
        },
      ]
    : [
        {
          id: "analogia",
          label: "Explicar fácil",
          prompt: `Me explique o conceito principal de ${
            moduloTitulo || "Ponteiros e Memória em C"
          } passo a passo citando os slides.`,
          icone: Lightbulb,
        },
        {
          id: "exemplo_codigo",
          label: "Código em C",
          prompt:
            "Mostre e explique linha por linha o código em C deste módulo (ponteiros, malloc/calloc ou ordenação).",
          icone: Code2,
        },
        {
          id: "desenhar_lousa",
          label: "Passo a passo",
          prompt:
            "Mostre o rastreamento passo a passo na memória RAM para este assunto.",
          icone: GitBranch,
        },
        {
          id: "passar_quiz",
          label: "Revisão de Prova",
          prompt: "Quais são os pontos mais cobrados em prova neste módulo em C?",
          icone: HelpCircle,
        },
      ];

  const perguntasIniciais = ehCSharp
    ? [
        "Qual a diferença entre Parâmetro e Argumento em um método C#?",
        "Quando devo criar um método void e quando usar tipo + return?",
        "Como funciona int.TryParse(texto, out int numero) e quando usar try/catch?",
        "Por que usamos tarefas.RemoveAt(numero - 1) em uma List<string>?",
      ]
    : ehRedes
    ? [
        "Como calcular o Salto (256 - Octeto Misto) e o Broadcast no /26?",
        "Por que não existe sub-rede ímpar nem broadcast par (3 Regras de Ouro)?",
        "Qual a diferença entre uma rede /24 (254 hosts) e a Super-rede /23 (510 hosts)?",
        "Explique o Desafio 2: IP 172.16.40.30 com máscara 255.255.192.0 (/18)",
      ]
    : [
        "Por que swap_errado(x, y) falha e swap_correto(&x, &y) funciona em C?",
        "Qual a diferença entre malloc, calloc, realloc e free em <stdlib.h>?",
        "Mostre o passo a passo do Insertion Sort no vetor [23, 4, 67, -8, 21]",
        "Como funciona o algoritmo em C dos 3 passos do Triângulo de Pascal?",
      ];

  useEffect(() => {
    fimRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [mensagens.length, enviando]);

  const submeter = (e: React.FormEvent) => {
    e.preventDefault();
    const limpo = texto.trim();
    if (!limpo || enviando) return;
    setTexto("");
    onEnviar(limpo);
  };

  const ultimaMensagemProf = [...mensagens]
    .reverse()
    .find((m) => m.role === "assistant");

  return (
    <section className="flex h-full min-h-0 flex-col rounded-2xl border border-slate-800 bg-slate-900/85 shadow-lg">
      {/* Cabeçalho do Chat */}
      <div className="flex items-center justify-between border-b border-slate-800 px-4 py-3.5">
        <div>
          <h3 className="text-sm font-bold text-slate-100">
            Tira-Dúvidas com o Professor
          </h3>
          <p className="text-[11px] text-slate-400">
            Respostas completas ancoradas nos slides do Prof. Luiz Guilherme (MULTIVIX)
          </p>
        </div>
        <Sparkles className="h-4 w-4 text-emerald-400" />
      </div>

      {/* Lista de Mensagens */}
      <div className="min-h-0 flex-1 space-y-4 overflow-y-auto p-4">
        {mensagens.length === 0 && (
          <div className="space-y-3 rounded-2xl border border-slate-800 bg-slate-950/70 p-4 text-xs leading-relaxed text-slate-300">
            <p className="font-bold text-emerald-300">
              Clique em uma dúvida frequente abaixo ou digite sua pergunta:
            </p>
            <div className="flex flex-col gap-2">
              {perguntasIniciais.map((perg, idx) => (
                <button
                  key={idx}
                  type="button"
                  onClick={() => onEnviar(perg)}
                  className="rounded-xl border border-slate-800 bg-slate-900/90 px-3 py-2 text-left text-xs font-medium text-slate-200 transition hover:border-emerald-500/40 hover:bg-emerald-500/10 hover:text-emerald-200"
                >
                  💬 {perg}
                </button>
              ))}
            </div>
          </div>
        )}

        {mensagens.map((msg) => {
          const ehAluno = msg.role === "user";
          return (
            <div
              key={msg.id}
              className={`flex flex-col ${ehAluno ? "items-end" : "items-start"}`}
            >
              <div
                className={`max-w-[96%] rounded-2xl px-4 py-3 text-xs leading-relaxed sm:text-sm ${
                  ehAluno
                    ? "rounded-br-sm bg-emerald-600/25 text-emerald-50 ring-1 ring-emerald-500/40"
                    : "rounded-bl-sm bg-slate-800/95 text-slate-100 ring-1 ring-slate-700/80"
                }`}
              >
                {ehAluno ? (
                  <p className="whitespace-pre-wrap font-medium">{msg.content}</p>
                ) : (
                  <div className="lousa-markdown space-y-2 text-xs sm:text-[13.5px]">
                    <ReactMarkdown remarkPlugins={[remarkGfm]}>
                      {msg.content}
                    </ReactMarkdown>
                  </div>
                )}

                {!ehAluno && msg.fontes && msg.fontes.length > 0 && (
                  <div className="mt-3 border-t border-slate-700/70 pt-2.5">
                    <span className="mb-1.5 flex items-center gap-1 text-[10px] font-bold uppercase tracking-wider text-cyan-300">
                      <BookMarked className="h-3 w-3" />
                      Slides & Fontes Consultadas ({msg.fontes.length})
                    </span>
                    <div className="flex flex-wrap gap-1.5">
                      {msg.fontes.slice(0, 3).map((fonte, idx) => (
                        <button
                          key={`${fonte.titulo}-${idx}`}
                          type="button"
                          onClick={() => setFonteAberta(fonte)}
                          className="inline-flex items-center gap-1 rounded-md border border-cyan-500/30 bg-cyan-500/10 px-2 py-0.5 text-[11px] text-cyan-200 hover:bg-cyan-500/20"
                        >
                          <span className="font-bold uppercase opacity-75">
                            {fonte.fonte === "materias_local" ? "SLIDE" : fonte.fonte}
                          </span>
                          <span className="max-w-[165px] truncate">{fonte.titulo}</span>
                        </button>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            </div>
          );
        })}

        {Boolean(enviando) && (
          <div className="flex items-start">
            <div className="rounded-2xl rounded-bl-sm border border-slate-700 bg-slate-800/80 px-4 py-3 text-xs text-slate-300">
              Consultando slides do Prof. Luiz Guilherme e preparando explicação...
            </div>
          </div>
        )}
        <div ref={fimRef} />
      </div>

      {/* Preview da fonte clicada */}
      {fonteAberta && (
        <div className="mx-3 mb-2 rounded-xl border border-cyan-500/30 bg-slate-950/95 p-3 text-xs">
          <div className="flex items-start justify-between gap-2">
            <div>
              <p className="font-semibold text-cyan-200">{fonteAberta.titulo}</p>
              <span className="text-[10px] uppercase text-slate-400">
                Fonte: {fonteAberta.fonte}
              </span>
            </div>
            <button
              type="button"
              onClick={() => setFonteAberta(null)}
              className="text-[11px] text-slate-400 hover:text-slate-200"
            >
              Fechar
            </button>
          </div>
          {fonteAberta.trecho && (
            <p className="mt-1.5 line-clamp-4 text-slate-300">{fonteAberta.trecho}</p>
          )}
          {fonteAberta.url && fonteAberta.url.startsWith("http") && (
            <a
              href={fonteAberta.url}
              target="_blank"
              rel="noreferrer"
              className="mt-2 inline-flex items-center gap-1 text-cyan-300 hover:underline"
            >
              Abrir referência original
              <ExternalLink className="h-3 w-3" />
            </a>
          )}
        </div>
      )}

      {/* Próximos passos sugeridos */}
      {ultimaMensagemProf?.sugestoes && ultimaMensagemProf.sugestoes.length > 0 && !enviando && (
        <div className="border-t border-slate-800/80 px-3.5 pt-2.5">
          <div className="flex flex-wrap gap-1.5 pb-1.5">
            {ultimaMensagemProf.sugestoes.map((sug, i) => (
              <button
                key={i}
                type="button"
                onClick={() => onEnviar(sug)}
                className="rounded-lg border border-emerald-500/25 bg-emerald-500/10 px-2.5 py-1 text-left text-[11px] text-emerald-200 hover:bg-emerald-500/20"
              >
                {sug}
              </button>
            ))}
          </div>
        </div>
      )}

      {/* Ações Rápidas Pedagógicas */}
      <div className="flex flex-wrap gap-1.5 border-t border-slate-800 px-3.5 py-2.5">
        {acoesRapidas.map((acao) => {
          const Icone = acao.icone;
          return (
            <button
              key={acao.id}
              type="button"
              disabled={Boolean(enviando)}
              onClick={() => onEnviar(acao.prompt, acao.id)}
              className="inline-flex items-center gap-1 rounded-lg border border-slate-700 bg-slate-950/70 px-2.5 py-1 text-[11px] font-medium text-slate-300 hover:border-emerald-500/40 hover:text-emerald-200 disabled:opacity-50"
            >
              <Icone className="h-3 w-3 text-emerald-400" />
              {acao.label}
            </button>
          );
        })}
      </div>

      {/* Formulário de Envio */}
      <form onSubmit={submeter} className="flex items-center gap-2 border-t border-slate-800 p-3.5">
        <input
          type="text"
          value={texto}
          onChange={(e) => setTexto(e.target.value)}
          placeholder={
            ehCSharp
              ? "Pergunte sobre Métodos C#, List<string>, TryParse, try/catch, Classes..."
              : ehRedes
              ? "Pergunte sobre Salto /26, Broadcast, /23, Gateway 8.8.8.8..."
              : "Pergunte sobre Ponteiros, swap_correto, malloc/calloc, Ordenação..."
          }
          className="flex-1 rounded-xl border border-slate-700 bg-slate-950 px-3.5 py-2.5 text-sm text-slate-100 placeholder:text-slate-500 focus:border-emerald-500 focus:outline-none"
        />
        <button
          type="submit"
          disabled={Boolean(enviando) || !texto.trim()}
          className="inline-flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-emerald-500 text-slate-950 transition hover:bg-emerald-400 disabled:opacity-40"
          title="Enviar pergunta"
        >
          <Send className="h-4 w-4" />
        </button>
      </form>
    </section>
  );
}
