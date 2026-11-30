import { useState } from "react";
import { CheckCircle2, FileDown, FileText, Loader2, Printer, X } from "lucide-react";

import { api } from "../services/api";
import type { LousaConteudo, Materia, ModuloMateria } from "../types/professor";

interface ModalExportarPDFProps {
  aberto: boolean;
  onFechar: () => void;
  materiaAtiva: Materia | null;
  moduloAtivo: ModuloMateria | null;
  lousaAtual: LousaConteudo | null;
}

type ModoExportacaoPDF = "modulo_atual" | "apostila_completa" | "simulado_20";

function escaparHtml(texto: string): string {
  return (texto || "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;");
}

function formatarNomeLinguagem(lang?: string): string {
  const l = (lang || "c").toLowerCase();
  if (l === "csharp" || l === "cs") return "C# (.NET)";
  if (l === "python" || l === "py") return "Python";
  return l.toUpperCase();
}

function converterMarkdownParaHtmlImprimivel(md: string): string {
  if (!md) return "";

  // Extrai blocos de código primeiro
  const blocosCodigo: string[] = [];
  let texto = md.replace(/```([a-zA-Z0-9_-]*)\n([\s\S]*?)```/g, (_m, lang, cod) => {
    const idx = blocosCodigo.length;
    blocosCodigo.push(
      `<pre class="codigo-bloco"><div class="codigo-topo">Código ${formatarNomeLinguagem(
        lang || "C"
      )}</div><code>${escaparHtml(cod.trim())}</code></pre>`
    );
    return `@@BLOCO_CODIGO_${idx}@@`;
  });

  // Converte tabelas Markdown
  const linhas = texto.split("\n");
  const saidaLinhas: string[] = [];
  let i = 0;

  while (i < linhas.length) {
    const linha = linhas[i];
    if (
      linha.trim().startsWith("|") &&
      i + 1 < linhas.length &&
      /^\|?[\s:-]+\|/.test(linhas[i + 1].trim())
    ) {
      const cabecalhos = linha
        .trim()
        .replace(/^\||\|$/g, "")
        .split("|")
        .map((c) => c.trim());
      i += 2;
      const linhasTabela: string[][] = [];
      while (i < linhas.length && linhas[i].trim().startsWith("|")) {
        const cols = linhas[i]
          .trim()
          .replace(/^\||\|$/g, "")
          .split("|")
          .map((c) => c.trim());
        linhasTabela.push(cols);
        i++;
      }
      const thHtml = cabecalhos.map((h) => `<th>${formatarInline(h)}</th>`).join("");
      const trHtml = linhasTabela
        .map(
          (row) =>
            `<tr>${row.map((c) => `<td>${formatarInline(c)}</td>`).join("")}</tr>`
        )
        .join("");
      saidaLinhas.push(
        `<table class="tabela-pdf"><thead><tr>${thHtml}</tr></thead><tbody>${trHtml}</tbody></table>`
      );
      continue;
    }

    if (linha.startsWith("### ")) {
      saidaLinhas.push(`<h3>${formatarInline(linha.slice(4))}</h3>`);
    } else if (linha.startsWith("## ")) {
      saidaLinhas.push(`<h2>${formatarInline(linha.slice(3))}</h2>`);
    } else if (linha.startsWith("# ")) {
      saidaLinhas.push(`<h1>${formatarInline(linha.slice(2))}</h1>`);
    } else if (linha.trim().startsWith("- ") || linha.trim().startsWith("* ")) {
      saidaLinhas.push(`<li>${formatarInline(linha.trim().slice(2))}</li>`);
    } else if (/^\d+\.\s+/.test(linha.trim())) {
      saidaLinhas.push(
        `<li>${formatarInline(linha.trim().replace(/^\d+\.\s+/, ""))}</li>`
      );
    } else if (linha.trim() === "---") {
      saidaLinhas.push(`<hr />`);
    } else if (linha.trim()) {
      saidaLinhas.push(`<p>${formatarInline(linha.trim())}</p>`);
    }
    i++;
  }

  let html = saidaLinhas.join("\n");
  html = html.replace(/@@BLOCO_CODIGO_(\d+)@@/g, (_m, idx) => blocosCodigo[Number(idx)] || "");
  return html;
}

function formatarInline(texto: string): string {
  let t = escaparHtml(texto);
  t = t.replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>");
  t = t.replace(/\*(.+?)\*/g, "<em>$1</em>");
  t = t.replace(/`([^`]+)`/g, "<code>$1</code>");
  return t;
}

export function ModalExportarPDF({
  aberto,
  onFechar,
  materiaAtiva,
  moduloAtivo,
  lousaAtual,
}: ModalExportarPDFProps) {
  const [modo, setModo] = useState<ModoExportacaoPDF>("modulo_atual");
  const [incluirGabarito, setIncluirGabarito] = useState(true);
  const [gerando, setGerando] = useState(false);
  const [exportandoMd, setExportandoMd] = useState(false);
  const [caminhoMdSalvo, setCaminhoMdSalvo] = useState("");
  const [erro, setErro] = useState("");

  if (!aberto || !materiaAtiva) return null;

  const exportarMarkdownParaVSCode = async () => {
    setExportandoMd(true);
    setErro("");
    setCaminhoMdSalvo("");
    try {
      const res = await api.exportarMarkdownVSCode({
        materia_id: materiaAtiva.id,
        modo,
        modulo_id: moduloAtivo?.id,
        incluir_gabarito: incluirGabarito,
      });
      setCaminhoMdSalvo(res.caminho_arquivo);

      // Também faz download automático do arquivo .md no navegador
      const blob = new Blob([res.conteudo_markdown], {
        type: "text/markdown;charset=utf-8",
      });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = res.nome_arquivo;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      URL.revokeObjectURL(url);
    } catch (e) {
      setErro(
        e instanceof Error
          ? e.message
          : "Não foi possível exportar o arquivo Markdown (.md)."
      );
    } finally {
      setExportandoMd(false);
    }
  };

  const gerarPDF = async () => {
    setGerando(true);
    setErro("");
    try {
      let corpoHtml = "";
      let tituloDoc = `${materiaAtiva.codigo} - ${materiaAtiva.nome}`;

      if (modo === "modulo_atual") {
        const tituloMod = lousaAtual?.titulo || moduloAtivo?.titulo || materiaAtiva.nome;
        tituloDoc = `${materiaAtiva.codigo} · ${tituloMod}`;
        const md = lousaAtual?.markdown || moduloAtivo?.resumo || "";
        const cod = lousaAtual?.codigo || moduloAtivo?.exemplo_codigo || "";
        const lang = formatarNomeLinguagem(
          lousaAtual?.linguagem_codigo || moduloAtivo?.linguagem_codigo || "c"
        );

        corpoHtml = `
          <section class="modulo-secao">
            <div class="badge-topo">MÓDULO DE AULA · ${escaparHtml(materiaAtiva.nome.toUpperCase())}</div>
            <h1>${escaparHtml(tituloMod)}</h1>
            ${converterMarkdownParaHtmlImprimivel(md)}
            ${
              cod.trim()
                ? `<h2>Código-Fonte Completo Comentado (${lang})</h2>
                   <pre class="codigo-bloco"><code>${escaparHtml(cod.trim())}</code></pre>`
                : ""
            }
          </section>
        `;
      } else if (modo === "apostila_completa") {
        const dados = await api.obterApostilaCompleta(materiaAtiva.id);
        tituloDoc = `Apostila Completa — ${dados.materia.nome} (${dados.materia.codigo})`;

        corpoHtml = dados.modulos_completos
          .map(
            (mod, idx) => `
            <section class="modulo-secao ${idx > 0 ? "quebra-pagina" : ""}">
              <div class="badge-topo">MÓDULO ${mod.ordem} DE ${dados.modulos_completos.length} · ${escaparHtml(
              dados.materia.nome
            )}</div>
              <h1>${mod.ordem}. ${escaparHtml(mod.titulo)}</h1>
              <p class="resumo-box"><strong>Resumo:</strong> ${escaparHtml(mod.resumo)}</p>
              ${converterMarkdownParaHtmlImprimivel(mod.conteudo_markdown)}
              ${
                mod.exemplo_codigo?.trim()
                  ? `<h2>Laboratório de Código (${formatarNomeLinguagem(mod.linguagem_codigo)})</h2>
                     <pre class="codigo-bloco"><code>${escaparHtml(mod.exemplo_codigo.trim())}</code></pre>`
                  : ""
              }
            </section>
          `
          )
          .join("\n");
      } else {
        const sim = await api.obterSimulado(materiaAtiva.id);
        tituloDoc = sim.titulo;
        const letras = ["A", "B", "C", "D", "E"];

        const questoesHtml = sim.questoes
          .map(
            (q) => `
            <div class="questao-card">
              <div class="questao-meta">
                <strong>Questão ${q.numero} de ${sim.total_questoes}</strong>
                <span>Tema: ${escaparHtml(q.tema)} · Nível: ${escaparHtml(q.dificuldade)}</span>
              </div>
              <p class="questao-enunciado">${formatarInline(q.enunciado)}</p>
              ${
                q.codigo_c?.trim()
                  ? `<pre class="codigo-bloco"><code>${escaparHtml(q.codigo_c.trim())}</code></pre>`
                  : ""
              }
              <ul class="alternativas-lista">
                ${q.alternativas
                  .map(
                    (alt, idx) =>
                      `<li><strong>(${letras[idx] || idx + 1})</strong> ${formatarInline(alt)}</li>`
                  )
                  .join("")}
              </ul>
              ${
                incluirGabarito
                  ? `<div class="gabarito-box">
                       <strong>✔ Gabarito Oficial: Alternativa (${letras[q.correta_indice]})</strong>
                       ${converterMarkdownParaHtmlImprimivel(q.explicacao)}
                       <small>📚 Fonte: ${escaparHtml(q.fonte)}</small>
                     </div>`
                  : ""
              }
            </div>
          `
          )
          .join("\n");

        corpoHtml = `
          <section class="modulo-secao">
            <div class="badge-topo">SIMULADO OFICIAL DE PROVA (20 QUESTÕES DE A a E) · MULTIVIX</div>
            <h1>${escaparHtml(sim.titulo)}</h1>
            ${questoesHtml}
          </section>
        `;
      }

      const janela = window.open("", "_blank", "width=1024,height=800");
      if (!janela) {
        setErro("O navegador bloqueou a janela de impressão. Permita pop-ups para localhost:5173.");
        setGerando(false);
        return;
      }

      const documentoCompleto = `<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8" />
  <title>${escaparHtml(tituloDoc)}</title>
  <style>
    @page {
      size: A4 landscape;
      margin: 12mm 14mm;
    }
    * {
      box-sizing: border-box;
    }
    body {
      font-family: "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      color: #0f172a;
      background: #ffffff;
      line-height: 1.65;
      font-size: 11.5pt;
      margin: 0;
      padding: 0;
    }
    .barra-acoes-tela {
      position: sticky;
      top: 0;
      z-index: 50;
      display: flex;
      align-items: center;
      justify-content: space-between;
      background: #0f172a;
      color: #f8fafc;
      padding: 12px 24px;
      border-bottom: 3px solid #10b981;
    }
    .btn-imprimir {
      background: #10b981;
      color: #022c22;
      border: none;
      padding: 9px 18px;
      border-radius: 8px;
      font-weight: 700;
      font-size: 13px;
      cursor: pointer;
    }
    .container-a4 {
      max-width: 860px;
      margin: 24px auto;
      padding: 0 20px 40px;
    }
    .cabecalho-institucional {
      border-bottom: 2px solid #0f172a;
      padding-bottom: 12px;
      margin-bottom: 22px;
      display: flex;
      justify-content: space-between;
      align-items: flex-end;
    }
    .badge-topo {
      display: inline-block;
      background: #ecfdf5;
      color: #065f46;
      border: 1px solid #6ee7b7;
      font-size: 9pt;
      font-weight: 700;
      padding: 3px 10px;
      border-radius: 6px;
      margin-bottom: 8px;
    }
    h1 {
      font-size: 18pt;
      color: #064e3b;
      margin: 6px 0 14px;
      border-bottom: 1px solid #cbd5e1;
      padding-bottom: 6px;
    }
    h2 {
      font-size: 13.5pt;
      color: #0f172a;
      margin-top: 20px;
      margin-bottom: 8px;
      background: #f1f5f9;
      padding: 6px 10px;
      border-left: 4px solid #10b981;
      border-radius: 4px;
    }
    h3 {
      font-size: 11.5pt;
      color: #1e293b;
      margin-top: 14px;
      margin-bottom: 6px;
    }
    p, li {
      color: #1e293b;
      margin-bottom: 8px;
    }
    code {
      font-family: Consolas, "Courier New", monospace;
      background: #f1f5f9;
      border: 1px solid #cbd5e1;
      padding: 1px 5px;
      border-radius: 4px;
      font-size: 10pt;
      color: #0f172a;
    }
    .codigo-bloco {
      background: #0f172a;
      color: #e2e8f0;
      padding: 14px;
      border-radius: 8px;
      overflow-x: auto;
      font-family: Consolas, "Courier New", monospace;
      font-size: 9.5pt;
      line-height: 1.5;
      margin: 12px 0;
      page-break-inside: avoid;
    }
    .codigo-bloco code {
      background: transparent;
      border: none;
      color: #e2e8f0;
      padding: 0;
    }
    .codigo-topo {
      font-size: 8.5pt;
      font-weight: bold;
      color: #34d399;
      margin-bottom: 6px;
      text-transform: uppercase;
    }
    .tabela-pdf {
      width: 100%;
      border-collapse: collapse;
      margin: 14px 0;
      font-size: 10pt;
      page-break-inside: avoid;
    }
    .tabela-pdf th, .tabela-pdf td {
      border: 1px solid #94a3b8;
      padding: 7px 10px;
      text-align: left;
    }
    .tabela-pdf th {
      background: #e2e8f0;
      color: #0f172a;
      font-weight: 700;
    }
    .resumo-box {
      background: #f8fafc;
      border: 1px solid #cbd5e1;
      padding: 10px 14px;
      border-radius: 8px;
    }
    .questao-card {
      border: 1px solid #cbd5e1;
      border-radius: 10px;
      padding: 14px 16px;
      margin-bottom: 16px;
      page-break-inside: avoid;
    }
    .questao-meta {
      display: flex;
      justify-content: space-between;
      font-size: 9.5pt;
      color: #475569;
      border-bottom: 1px dashed #cbd5e1;
      padding-bottom: 6px;
      margin-bottom: 8px;
    }
    .alternativas-lista {
      list-style: none;
      padding-left: 0;
      margin: 10px 0;
    }
    .alternativas-lista li {
      padding: 4px 0;
    }
    .gabarito-box {
      background: #ecfdf5;
      border-left: 4px solid #10b981;
      padding: 10px 12px;
      border-radius: 6px;
      font-size: 10pt;
      margin-top: 10px;
    }
    .quebra-pagina {
      page-break-before: always;
    }
    @media print {
      .barra-acoes-tela {
        display: none !important;
      }
      .container-a4 {
        margin: 0;
        padding: 0;
        max-width: 100%;
      }
    }
  </style>
</head>
<body>
  <div class="barra-acoes-tela">
    <div>
      <strong>📄 Visualização Pronta para PDF:</strong> ${escaparHtml(tituloDoc)}
      <span style="margin-left: 10px; font-size: 12px; color: #94a3b8;">
        (Na janela de impressão, escolha o destino <strong>"Salvar como PDF"</strong>)
      </span>
    </div>
    <button class="btn-imprimir" onclick="window.print()">🖨️ Salvar como PDF Agora</button>
  </div>

  <div class="container-a4">
    <div class="cabecalho-institucional">
      <div>
        <strong style="font-size: 14pt; color: #064e3b;">ProjetoProfessor · MULTIVIX</strong><br/>
        <span style="font-size: 10pt; color: #475569;">
          Disciplina: ${escaparHtml(materiaAtiva.nome)} (${escaparHtml(materiaAtiva.codigo)}) · Material Base: Prof. Luiz Guilherme G. F. Spolador
        </span>
      </div>
      <div style="font-size: 9.5pt; color: #64748b; text-align: right;">
        Caderno Acadêmico Formatado A4
      </div>
    </div>

    ${corpoHtml}
  </div>

  <script>
    window.onload = function() {
      setTimeout(function() {
        window.print();
      }, 350);
    };
  </script>
</body>
</html>`;

      janela.document.open();
      janela.document.write(documentoCompleto);
      janela.document.close();
      onFechar();
    } catch (e) {
      setErro(
        e instanceof Error ? e.message : "Não foi possível gerar o documento PDF."
      );
    } finally {
      setGerando(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/80 p-4 backdrop-blur-sm">
      <div className="w-full max-w-xl rounded-2xl border border-slate-700 bg-slate-900 p-6 shadow-2xl">
        <div className="flex items-start justify-between gap-3 border-b border-slate-800 pb-4">
          <div className="flex items-center gap-3">
            <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-emerald-500/20 text-emerald-300">
              <FileDown className="h-6 w-6" />
            </div>
            <div>
              <h2 className="text-lg font-bold text-white">
                Transformar em PDF (Formato A4 Acadêmico)
              </h2>
              <p className="text-xs text-slate-400">
                {materiaAtiva.nome} ({materiaAtiva.codigo}) · Slides Prof. Luiz Guilherme (MULTIVIX)
              </p>
            </div>
          </div>
          <button
            type="button"
            onClick={onFechar}
            className="rounded-lg p-1.5 text-slate-400 hover:bg-slate-800 hover:text-white"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        <div className="mt-5 space-y-3">
          <p className="text-xs font-bold uppercase tracking-wider text-slate-400">
            Escolha o que deseja transformar em PDF:
          </p>

          {[
            {
              id: "modulo_atual",
              titulo: "1. Aula & Slides do Módulo Atual",
              desc: `Gera o PDF de "${
                lousaAtual?.titulo || moduloAtivo?.titulo || "Módulo Atual"
              }" com tabelas, fórmulas e código comentado.`,
            },
            {
              id: "apostila_completa",
              titulo: `2. Apostila Completa da Disciplina (${materiaAtiva.modulos.length} Módulos)`,
              desc: `Reúne todos os ${materiaAtiva.modulos.length} módulos de ${materiaAtiva.nome} em um único livro/apostila A4 completo para estudo.`,
            },
            {
              id: "simulado_20",
              titulo: "3. Caderno de Prova: Simulado 20 Questões (A–E)",
              desc: "Exporta as 20 questões de múltipla escolha (A a E) prontas para impressão ou resolução no tablet/PC.",
            },
          ].map((op) => {
            const selecionado = modo === op.id;
            return (
              <button
                key={op.id}
                type="button"
                onClick={() => setModo(op.id as ModoExportacaoPDF)}
                className={`flex w-full items-start gap-3.5 rounded-xl border p-4 text-left transition ${
                  selecionado
                    ? "border-emerald-400 bg-emerald-500/15 text-white ring-1 ring-emerald-400/40"
                    : "border-slate-800 bg-slate-950/70 text-slate-300 hover:border-slate-700"
                }`}
              >
                <FileText
                  className={`mt-0.5 h-5 w-5 shrink-0 ${
                    selecionado ? "text-emerald-400" : "text-slate-500"
                  }`}
                />
                <div className="flex-1">
                  <div className="flex items-center justify-between">
                    <span className="text-sm font-bold">{op.titulo}</span>
                    {selecionado && (
                      <CheckCircle2 className="h-4 w-4 text-emerald-400" />
                    )}
                  </div>
                  <p className="mt-1 text-xs leading-relaxed text-slate-400">
                    {op.desc}
                  </p>
                </div>
              </button>
            );
          })}

          {modo === "simulado_20" && (
            <label className="mt-2 flex cursor-pointer items-center gap-2.5 rounded-xl border border-slate-800 bg-slate-950/60 px-4 py-3 text-xs text-slate-200">
              <input
                type="checkbox"
                checked={incluirGabarito}
                onChange={(e) => setIncluirGabarito(e.target.checked)}
                className="h-4 w-4 rounded accent-emerald-500"
              />
              <span>
                Incluir <strong>Gabarito Oficial Comentado e Fontes</strong> abaixo de cada questão no PDF
              </span>
            </label>
          )}

          {caminhoMdSalvo && (
            <div className="rounded-xl border border-emerald-500/40 bg-emerald-950/35 px-3.5 py-2.5 text-xs text-emerald-200">
              <strong>✔ Arquivo Markdown (.md) salvo para a extensão Markdown PDF!</strong>
              <p className="mt-1 font-mono text-[11px] text-emerald-300 break-all">
                {caminhoMdSalvo}
              </p>
              <p className="mt-1 text-[11px] text-slate-300">
                Abra este arquivo no VS Code, clique com o botão direito e escolha <strong>Markdown PDF: Export (pdf)</strong>.
              </p>
            </div>
          )}

          {erro && (
            <p className="rounded-xl border border-rose-500/40 bg-rose-950/40 px-3.5 py-2.5 text-xs text-rose-200">
              {erro}
            </p>
          )}
        </div>

        <div className="mt-6 flex flex-wrap items-center justify-end gap-2.5 border-t border-slate-800 pt-4">
          <button
            type="button"
            onClick={onFechar}
            className="rounded-xl border border-slate-700 px-3.5 py-2 text-xs font-semibold text-slate-300 hover:bg-slate-800"
          >
            Fechar
          </button>

          <button
            type="button"
            disabled={exportandoMd || gerando}
            onClick={() => void exportarMarkdownParaVSCode()}
            className="inline-flex items-center gap-1.5 rounded-xl border border-sky-400/50 bg-sky-500/15 px-4 py-2.5 text-xs font-bold text-sky-200 transition hover:bg-sky-500/25 disabled:opacity-50"
          >
            {exportandoMd ? (
              <>
                <Loader2 className="h-4 w-4 animate-spin" />
                Gerando .MD...
              </>
            ) : (
              <>
                <FileText className="h-4 w-4 text-sky-300" />
                Exportar .MD (VS Code Markdown PDF)
              </>
            )}
          </button>

          <button
            type="button"
            disabled={gerando}
            onClick={() => void gerarPDF()}
            className="inline-flex items-center gap-2 rounded-xl bg-emerald-500 px-5 py-2.5 text-xs font-bold text-slate-950 shadow-md transition hover:bg-emerald-400 disabled:opacity-50"
          >
            {gerando ? (
              <>
                <Loader2 className="h-4 w-4 animate-spin" />
                Preparando PDF...
              </>
            ) : (
              <>
                <Printer className="h-4 w-4" />
                Gerar e Salvar como PDF
              </>
            )}
          </button>
        </div>
      </div>
    </div>
  );
}

