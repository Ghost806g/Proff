import { useState } from "react";
import { ChevronLeft, ChevronRight, Cpu, Layers, Play } from "lucide-react";

interface IlustracoesDidaticasProps {
  materiaId: string;
  moduloId?: string | null;
  tituloLousa: string;
}

const PASSOS_INSERTION = [
  {
    etapa: "Sem Ordenar (Estado Inicial — Slide 5)",
    vetor: [23, 4, 67, -8, 21],
    destaqueIdx: -1,
    movidos: [] as number[],
    ordenadosAte: 0,
    legenda: "Vetor original de N = 5 elementos. A posição 0 (23) já começa como a 'primeira carta na mão'.",
  },
  {
    etapa: "i = 1 · aux = V[1] = 4 (Slide 5)",
    vetor: [4, 23, 67, -8, 21],
    destaqueIdx: 0,
    movidos: [1],
    ordenadosAte: 1,
    legenda: "Compara aux = 4 com V[0] = 23. Como 4 < 23, desloca o 23 uma posição para a frente (V[1] = 23) e insere 4 em V[0].",
  },
  {
    etapa: "i = 2 · aux = V[2] = 67 (Slide 5)",
    vetor: [4, 23, 67, -8, 21],
    destaqueIdx: 2,
    movidos: [],
    ordenadosAte: 2,
    legenda: "Nenhum valor à esquerda (4, 23) é maior do que V[2] = 67: Manter na mesma posição!",
  },
  {
    etapa: "i = 3 · aux = V[3] = -8 (Slide 4 e 6)",
    vetor: [-8, 4, 23, 67, 21],
    destaqueIdx: 0,
    movidos: [1, 2, 3],
    ordenadosAte: 3,
    legenda: "-8 é menor que 67, 23 e 4! Move as 3 cartas maiores uma posição para a frente e insere -8 na posição vaga V[0].",
  },
  {
    etapa: "i = 4 · aux = V[4] = 21 → Ordenado! (Slide 6)",
    vetor: [-8, 4, 21, 23, 67],
    destaqueIdx: 2,
    movidos: [3, 4],
    ordenadosAte: 4,
    legenda: "21 é menor que 67 e 23: desloca 23 e 67 para a frente e insere 21 na posição V[2]. Array 100% ordenado!",
  },
];

const PASSOS_BUBBLE = [
  {
    etapa: "Sem Ordenar (Estado Inicial — Slide 15)",
    vetor: [23, 4, 67, -8, 21],
    comparados: [0, 1],
    legenda: "Início do do-while(continua != 0): compara pares adjacentes V[i] e V[i+1].",
  },
  {
    etapa: "Fim da 1ª Iteração do-while (Slide 15)",
    vetor: [4, 23, -8, 21, 67],
    comparados: [4],
    legenda: "Trocou (23,4), manteve (23,67), trocou (67,-8) e trocou (67,21). O maior valor (67) borbulhou até a última posição!",
  },
  {
    etapa: "Fim da 2ª Iteração do-while (Slide 16)",
    vetor: [4, -8, 21, 23, 67],
    comparados: [3, 4],
    legenda: "Manteve (4,23), trocou (23,-8) e trocou (23,21). O segundo maior valor (23) chegou à penúltima posição!",
  },
  {
    etapa: "Fim da 3ª Iteração do-while (Slide 17)",
    vetor: [-8, 4, 21, 23, 67],
    comparados: [0, 1],
    legenda: "Trocou (4,-8) logo em i=0 e manteve (4,21). Na 4ª iteração não há mudanças (continua == 0) e o algoritmo termina!",
  },
];

const PASSOS_SELECTION = [
  {
    etapa: "i = 0 · Procura o menor em [0..4] (Slide 23)",
    vetor: [-8, 4, 67, 23, 21],
    comparados: [0, 3],
    legenda: "O menor valor do array é V[3] = -8. Faz 1 única troca entre V[0] (23) e V[3] (-8).",
  },
  {
    etapa: "i = 1 · Procura o menor em [1..4] (Slide 23)",
    vetor: [-8, 4, 67, 23, 21],
    comparados: [1],
    legenda: "Nenhuma posição à frente é menor do que V[1] = 4: Manter sem troca!",
  },
  {
    etapa: "i = 2 · Procura o menor em [2..4] (Slide 24)",
    vetor: [-8, 4, 21, 23, 67],
    comparados: [2, 4],
    legenda: "O menor entre {67, 23, 21} é V[4] = 21. Troca V[2] (67) com V[4] (21).",
  },
  {
    etapa: "i = 3 · Finalizado! (Slide 24)",
    vetor: [-8, 4, 21, 23, 67],
    comparados: [3, 4],
    legenda: "Em i = 3, V[3] = 23 já é menor que V[4] = 67. Ordenação concluída com apenas 2 trocas no total!",
  },
];

export function IlustracoesDidaticas({
  materiaId,
  moduloId,
  tituloLousa,
}: IlustracoesDidaticasProps) {
  const [modoPonteiro, setModoPonteiro] = useState<"endereco" | "vetor" | "swap">("endereco");
  const [passoPascal, setPassoPascal] = useState<number>(2);
  const [algOrdenacao, setAlgOrdenacao] = useState<"insertion" | "bubble" | "selection" | "merge">("insertion");
  const [passoOrd, setPassoOrd] = useState<number>(0);
  const [abaRedes, setAbaRedes] = useState<"subrede_c" | "subrede_b" | "cidr_23" | "regras_ouro">("subrede_c");
  const [abaCSharp, setAbaCSharp] = useState<"metodos" | "list_indices" | "tryparse" | "projeto_tarefas">("metodos");

  const idEfetivo = (moduloId || "").toLowerCase();
  const tituloLower = (tituloLousa || "").toLowerCase();

  if (materiaId === "modelos_linguagem_3") {
    return (
      <div className="rounded-2xl border border-violet-500/35 bg-slate-950/90 p-4 shadow-md">
        <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
          <span className="inline-flex items-center gap-1.5 text-xs font-bold uppercase tracking-wider text-violet-300">
            <Cpu className="h-4 w-4" />
            Painel Visual Interativo — C# e .NET (Slides Prof. Antonio Izo Júnior)
          </span>
          <div className="flex flex-wrap gap-1.5">
            {[
              { id: "metodos", label: "1. Métodos: Parâmetro vs Return" },
              { id: "list_indices", label: "2. List<string> e RemoveAt(n - 1)" },
              { id: "tryparse", label: "3. TryParse vs try / catch" },
              { id: "projeto_tarefas", label: "4. Projeto Tarefas + class Pessoa" },
            ].map((b) => (
              <button
                key={b.id}
                type="button"
                onClick={() =>
                  setAbaCSharp(
                    b.id as "metodos" | "list_indices" | "tryparse" | "projeto_tarefas"
                  )
                }
                className={`rounded-lg border px-2.5 py-1 text-xs font-semibold transition ${
                  abaCSharp === b.id
                    ? "border-violet-400 bg-violet-500/20 text-violet-100"
                    : "border-slate-700 bg-slate-900 text-slate-300 hover:border-slate-500"
                }`}
              >
                {b.label}
              </button>
            ))}
          </div>
        </div>

        {abaCSharp === "metodos" && (
          <div className="grid grid-cols-1 gap-3 text-xs sm:grid-cols-3">
            <div className="rounded-xl border border-emerald-500/40 bg-emerald-950/25 p-3.5">
              <p className="font-bold text-emerald-300">
                1. Parâmetro vs Argumento (Slide 6)
              </p>
              <p className="mt-1 font-mono text-slate-100">
                static void Saudar(<strong className="text-emerald-300">string nome</strong>)
              </p>
              <p className="mt-1 text-slate-300">
                • <strong>Parâmetro:</strong> <code>string nome</code> (a variável de entrada na definição).
                <br />• <strong>Argumento:</strong> <code>&quot;Ana&quot;</code> em{" "}
                <code>Saudar(&quot;Ana&quot;);</code> (o valor enviado na chamada).
              </p>
            </div>
            <div className="rounded-xl border border-sky-500/40 bg-sky-950/25 p-3.5">
              <p className="font-bold text-sky-300">
                2. Ação Sem Resposta: <code>void</code> (Slide 8)
              </p>
              <p className="mt-1 font-mono text-slate-100">
                static <strong className="text-sky-300">void</strong> MostrarMenu()
              </p>
              <p className="mt-1 text-slate-300">
                Executa uma ação direta (mostrar menu, imprimir lista). Pode usar{" "}
                <code>return;</code> vazio para sair mais cedo quando a lista está vazia!
              </p>
            </div>
            <div className="rounded-xl border border-amber-500/40 bg-amber-950/25 p-3.5">
              <p className="font-bold text-amber-300">
                3. Cálculo Com Resposta: <code>tipo + return</code>
              </p>
              <p className="mt-1 font-mono text-slate-100">
                static <strong className="text-amber-300">int</strong> Somar(int a, int b)
              </p>
              <p className="mt-1 text-slate-300">
                <code>return a + b;</code> entrega o resultado (<code>12</code>) para{" "}
                <code>int total = Somar(7, 5);</code>. O tipo deve combinar com o retorno!
              </p>
            </div>
          </div>
        )}

        {abaCSharp === "list_indices" && (
          <div className="space-y-3 text-xs">
            <div className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-violet-500/30 bg-violet-950/20 px-3 py-2">
              <span className="font-mono text-violet-200">
                <strong>List&lt;string&gt; tarefas = new();</strong> ·{" "}
                <code>Count = 3</code> · Último índice válido:{" "}
                <strong className="text-emerald-300">Count - 1 = 2</strong>
              </span>
              <span className="font-mono text-amber-300">
                Por que RemoveAt(numero - 1)? Pessoa vê 1..3 → Lista guarda em 0..2!
              </span>
            </div>
            <div className="grid grid-cols-1 gap-2.5 sm:grid-cols-3">
              {[
                { idx: 0, visao: 1, val: '"Estudar C# e .NET"' },
                { idx: 1, visao: 2, val: '"Praticar List<string>"' },
                { idx: 2, visao: 3, val: '"Refatorar em Métodos"' },
              ].map((item) => (
                <div
                  key={item.idx}
                  className="rounded-xl border border-slate-800 bg-slate-900/90 p-3"
                >
                  <div className="flex items-center justify-between">
                    <span className="rounded bg-emerald-500/20 px-2 py-0.5 font-mono text-[11px] font-bold text-emerald-300">
                      Índice Real: tarefas[{item.idx}]
                    </span>
                    <span className="rounded bg-amber-500/20 px-2 py-0.5 font-mono text-[11px] font-bold text-amber-300">
                      Tela: #{item.visao} (i + 1)
                    </span>
                  </div>
                  <p className="mt-2 font-mono text-sm font-bold text-white">
                    {item.val}
                  </p>
                </div>
              ))}
            </div>
          </div>
        )}

        {abaCSharp === "tryparse" && (
          <div className="grid grid-cols-1 gap-3 text-xs sm:grid-cols-2">
            <div className="rounded-xl border border-emerald-500/40 bg-emerald-950/25 p-3.5">
              <p className="font-bold text-emerald-300">
                Entrada Esperada do Usuário → <code>int.TryParse</code> (Slide 7)
              </p>
              <p className="mt-1 font-mono text-slate-100">
                if (int.TryParse(texto, out int numero))
              </p>
              <p className="mt-1 text-slate-300">
                Se o usuário digitar <code>&quot;abc&quot;</code>, retorna{" "}
                <code>false</code> sem lançar exceção e exibe aviso amigável. Se digitar{" "}
                <code>&quot;12&quot;</code>, retorna <code>true</code> e preenche{" "}
                <code>numero = 12</code>.
              </p>
            </div>
            <div className="rounded-xl border border-amber-500/40 bg-amber-950/25 p-3.5">
              <p className="font-bold text-amber-300">
                Falhas Inesperadas → <code>try / catch (FormatException)</code> (Slide 8)
              </p>
              <p className="mt-1 font-mono text-slate-100">
                try &#123; int v = int.Parse(texto!); &#125; catch (FormatException) &#123; ... &#125;
              </p>
              <p className="mt-1 text-slate-300">
                <code>try</code> executa o trecho que pode falhar; <code>catch</code>{" "}
                captura o erro específico e evita que o programa trave.
              </p>
            </div>
          </div>
        )}

        {abaCSharp === "projeto_tarefas" && (
          <div className="grid grid-cols-1 gap-2.5 text-xs sm:grid-cols-4">
            {[
              {
                num: "01",
                nome: "MostrarMenu()",
                desc: "Exibe as 4 opções no console dentro do laço while (opcao != 4).",
              },
              {
                num: "02",
                nome: "AdicionarTarefa(tarefas)",
                desc: "Lê o texto, valida que não está vazio e faz tarefas.Add(texto).",
              },
              {
                num: "03",
                nome: "ListarTarefas(tarefas)",
                desc: "Se Count == 0, faz return; senão exibe ${i + 1}. {tarefas[i]}.",
              },
              {
                num: "04",
                nome: "RemoverTarefa(tarefas)",
                desc: "Confirma 1 <= num <= Count com TryParse e faz RemoveAt(num - 1).",
              },
            ].map((m) => (
              <div
                key={m.num}
                className="rounded-xl border border-violet-500/35 bg-violet-950/20 p-3"
              >
                <span className="font-mono text-xs font-extrabold text-emerald-300">
                  {m.num}
                </span>
                <p className="mt-0.5 font-mono text-xs font-bold text-white">
                  {m.nome}
                </p>
                <p className="mt-1 text-[11px] text-slate-300">{m.desc}</p>
              </div>
            ))}
          </div>
        )}
      </div>
    );
  }

  if (materiaId === "redes_de_computadores_1") {
    return (
      <div className="rounded-2xl border border-sky-500/35 bg-slate-950/90 p-4 shadow-md">
        <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
          <span className="inline-flex items-center gap-1.5 text-xs font-bold uppercase tracking-wider text-sky-300">
            <Layers className="h-4 w-4" />
            Painel Visual Interativo — IPv4, CIDR e Sub-redes (Slides Prof. Luiz Guilherme)
          </span>
          <div className="flex flex-wrap gap-1.5">
            {[
              { id: "subrede_c", label: "1. Salto /26 (Desafio 1)" },
              { id: "subrede_b", label: "2. Classe B 3º Octeto (Desafio 2)" },
              { id: "cidr_23", label: "3. /24 vs Super-rede /23" },
              { id: "regras_ouro", label: "4. As 3 Regras de Ouro" },
            ].map((b) => (
              <button
                key={b.id}
                type="button"
                onClick={() =>
                  setAbaRedes(b.id as "subrede_c" | "subrede_b" | "cidr_23" | "regras_ouro")
                }
                className={`rounded-lg border px-2.5 py-1 text-xs font-semibold transition ${
                  abaRedes === b.id
                    ? "border-sky-400 bg-sky-500/20 text-sky-100"
                    : "border-slate-700 bg-slate-900 text-slate-300 hover:border-slate-500"
                }`}
              >
                {b.label}
              </button>
            ))}
          </div>
        </div>

        {abaRedes === "subrede_c" && (
          <div className="space-y-3 text-xs">
            <div className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-sky-500/30 bg-sky-950/20 px-3 py-2">
              <span className="font-mono text-sky-200">
                <strong>Máscara /26:</strong> 255.255.255.<strong>192</strong> (11000000₂) ·{" "}
                <strong>Salto:</strong> 256 - 192 = <strong className="text-emerald-300">64</strong>
              </span>
              <span className="font-mono text-amber-300">
                Sub-redes: 2² = 4 · Hosts válidos: 2⁶ - 2 = 62 por sub-rede
              </span>
            </div>

            <div className="grid grid-cols-1 gap-2.5 sm:grid-cols-4">
              {[
                {
                  sub: "1ª Sub-rede (Desafio 1)",
                  rede: "192.168.0.0",
                  hosts: ".1 até .62",
                  bcast: "192.168.0.63",
                  destaque: true,
                  nota: "192.168.0.20 e 192.168.0.55 estão AQUI (entre .1 e .62) → Falam direto via Switch!",
                },
                {
                  sub: "2ª Sub-rede (+64)",
                  rede: "192.168.0.64",
                  hosts: ".65 até .126",
                  bcast: "192.168.0.127",
                  destaque: false,
                  nota: "Começa no múltiplo par 64 e termina no Broadcast ímpar 127.",
                },
                {
                  sub: "3ª Sub-rede (+64)",
                  rede: "192.168.0.128",
                  hosts: ".129 até .190",
                  bcast: "192.168.0.191",
                  destaque: false,
                  nota: "Começa no múltiplo par 128 e termina no Broadcast ímpar 191.",
                },
                {
                  sub: "4ª Sub-rede (+64)",
                  rede: "192.168.0.192",
                  hosts: ".193 até .254",
                  bcast: "192.168.0.255",
                  destaque: false,
                  nota: "Começa no múltiplo par 192 e termina no Broadcast ímpar 255.",
                },
              ].map((s) => (
                <div
                  key={s.sub}
                  className={`rounded-xl border p-3 ${
                    s.destaque
                      ? "border-emerald-400/70 bg-emerald-950/30 ring-1 ring-emerald-400/40"
                      : "border-slate-800 bg-slate-900/80"
                  }`}
                >
                  <p className="font-bold text-sky-300">{s.sub}</p>
                  <p className="mt-1 font-mono text-[11px] text-emerald-300">
                    Rede (PAR): <strong>{s.rede}</strong>
                  </p>
                  <p className="font-mono text-[11px] text-slate-200">
                    Hosts: <strong>{s.hosts}</strong>
                  </p>
                  <p className="font-mono text-[11px] text-rose-300">
                    Broadcast (ÍMPAR): <strong>{s.bcast}</strong>
                  </p>
                  <p className="mt-1.5 text-[11px] text-slate-300">{s.nota}</p>
                </div>
              ))}
            </div>
          </div>
        )}

        {abaRedes === "subrede_b" && (
          <div className="space-y-3 text-xs">
            <div className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-amber-500/30 bg-amber-950/20 px-3 py-2">
              <span className="font-mono text-amber-200">
                <strong>Desafio 2 (Slide 21):</strong> IP <code>172.16.40.30</code> · Máscara{" "}
                <code>255.255.[192].0</code> (/18)
              </span>
              <span className="font-mono text-emerald-300">
                Octeto Misto = 3º Octeto (192) · Salto = 256 - 192 = 64 no 3º Octeto!
              </span>
            </div>

            <div className="grid grid-cols-1 gap-2.5 sm:grid-cols-4">
              {[
                {
                  faixa: "Bloco 0..63 (Contém 172.16.40.30!)",
                  rede: "172.16.0.0",
                  primeiro: "172.16.0.1",
                  ultimo: "172.16.63.254",
                  bcast: "172.16.63.255",
                  ativo: true,
                },
                {
                  faixa: "Bloco 64..127 (+64 no 3º octeto)",
                  rede: "172.16.64.0",
                  primeiro: "172.16.64.1",
                  ultimo: "172.16.127.254",
                  bcast: "172.16.127.255",
                  ativo: false,
                },
                {
                  faixa: "Bloco 128..191 (+64 no 3º octeto)",
                  rede: "172.16.128.0",
                  primeiro: "172.16.128.1",
                  ultimo: "172.16.191.254",
                  bcast: "172.16.191.255",
                  ativo: false,
                },
                {
                  faixa: "Bloco 192..255 (+64 no 3º octeto)",
                  rede: "172.16.192.0",
                  primeiro: "172.16.192.1",
                  ultimo: "172.16.255.254",
                  bcast: "172.16.255.255",
                  ativo: false,
                },
              ].map((b) => (
                <div
                  key={b.faixa}
                  className={`rounded-xl border p-3 ${
                    b.ativo
                      ? "border-amber-400/70 bg-amber-950/30 ring-1 ring-amber-400/40"
                      : "border-slate-800 bg-slate-900/80"
                  }`}
                >
                  <p className="font-bold text-amber-300">{b.faixa}</p>
                  <p className="mt-1 font-mono text-[11px] text-emerald-300">Rede: {b.rede}</p>
                  <p className="font-mono text-[11px] text-slate-200">
                    Hosts: {b.primeiro} → {b.ultimo}
                  </p>
                  <p className="font-mono text-[11px] font-bold text-rose-300">
                    Broadcast: {b.bcast}
                  </p>
                </div>
              ))}
            </div>
          </div>
        )}

        {abaRedes === "cidr_23" && (
          <div className="grid grid-cols-1 gap-3 text-xs sm:grid-cols-2">
            <div className="rounded-xl border border-slate-700 bg-slate-900/80 p-3.5">
              <p className="font-bold text-sky-300">
                Padrão Classe C: <code>192.168.0.0/24</code> (Slide 37)
              </p>
              <p className="mt-1 font-mono text-slate-200">
                Máscara: 255.255.255.0 (24 bits 1 e 8 bits 0)
              </p>
              <p className="mt-1 font-mono text-emerald-300">
                Faixa: 192.168.0.0 até 192.168.0.255
              </p>
              <p className="mt-1 text-slate-300">
                Capacidade: <strong>2⁸ - 2 = 254 computadores (hosts válidos)</strong>.
              </p>
            </div>
            <div className="rounded-xl border border-emerald-500/40 bg-emerald-950/25 p-3.5">
              <p className="font-bold text-emerald-300">
                Super-rede CIDR: <code>192.168.0.0/23</code> (Slides 38 a 40)
              </p>
              <p className="mt-1 font-mono text-slate-200">
                Máscara: 255.255.254.0 (23 bits 1 e 9 bits 0)
              </p>
              <p className="mt-1 font-mono text-amber-300">
                Faixa Unificada: 192.168.0.0 até 192.168.1.255
              </p>
              <p className="mt-1 text-slate-300">
                Capacidade: <strong>2⁹ - 2 = 510 computadores</strong> (funde as redes{" "}
                <code>.0.x</code> e <code>.1.x</code>!).
              </p>
            </div>
          </div>
        )}

        {abaRedes === "regras_ouro" && (
          <div className="grid grid-cols-1 gap-3 text-xs sm:grid-cols-3">
            <div className="rounded-xl border border-emerald-500/40 bg-emerald-950/25 p-3.5">
              <p className="font-bold text-emerald-300">1. Não Existe Sub-rede Ímpar!</p>
              <p className="mt-1 text-slate-200">
                Como os saltos são potências de 2 (4, 8, 16, 32, 64, 128), o endereço de{" "}
                <strong>Rede (Network ID)</strong> é <strong>SEMPRE PAR</strong> (ex:{" "}
                <code>.0</code>, <code>.64</code>, <code>.128</code>, <code>.192</code>).
              </p>
            </div>
            <div className="rounded-xl border border-rose-500/40 bg-rose-950/25 p-3.5">
              <p className="font-bold text-rose-300">2. Não Existe Broadcast Par!</p>
              <p className="mt-1 text-slate-200">
                Como o Broadcast é <code>(Próxima Rede Par - 1)</code>, o endereço de{" "}
                <strong>Broadcast</strong> é <strong>SEMPRE ÍMPAR</strong> (ex: <code>.63</code>,{" "}
                <code>.127</code>, <code>.191</code>, <code>.255</code>).
              </p>
            </div>
            <div className="rounded-xl border border-amber-500/40 bg-amber-950/25 p-3.5">
              <p className="font-bold text-amber-300">3. Os 2 Intocáveis (- 2)</p>
              <p className="mt-1 text-slate-200">
                Jamais configure em um PC, servidor ou roteador o <strong>1º endereço</strong>{" "}
                (Network ID) ou o <strong>último endereço</strong> (Broadcast) da sub-rede!
              </p>
            </div>
          </div>
        )}
      </div>
    );
  }

  // 1. Visualizador de Ponteiros (Módulo 1)
  if (idEfetivo.includes("ponteiro") || tituloLower.includes("ponteiro")) {
    return (
      <div className="rounded-2xl border border-emerald-500/35 bg-slate-950/90 p-4 shadow-md">
        <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
          <span className="inline-flex items-center gap-1.5 text-xs font-bold uppercase tracking-wider text-emerald-300">
            <Cpu className="h-4 w-4" />
            Mapa Visual de Memória RAM — Ponteiros em C (Slides Prof. Luiz Guilherme)
          </span>
          <div className="flex flex-wrap gap-1.5">
            {[
              { id: "endereco", label: "1. & e * (ptr_idade)" },
              { id: "vetor", label: "2. Vetor e ptr_num++ (+4B)" },
              { id: "swap", label: "3. swap_errado vs swap_correto" },
            ].map((b) => (
              <button
                key={b.id}
                type="button"
                onClick={() => setModoPonteiro(b.id as "endereco" | "vetor" | "swap")}
                className={`rounded-lg border px-2.5 py-1 text-xs font-semibold transition ${
                  modoPonteiro === b.id
                    ? "border-emerald-400 bg-emerald-500/20 text-emerald-200"
                    : "border-slate-700 bg-slate-900 text-slate-300 hover:border-slate-500"
                }`}
              >
                {b.label}
              </button>
            ))}
          </div>
        </div>

        {modoPonteiro === "endereco" && (
          <div className="grid grid-cols-1 gap-3 md:grid-cols-3">
            <div className="rounded-xl border border-sky-500/40 bg-sky-950/25 p-3.5 text-xs">
              <div className="flex items-center justify-between text-[11px] text-sky-300">
                <span className="font-mono font-bold">End: 0x7ffe20</span>
                <span>int **pp_x</span>
              </div>
              <p className="mt-2 font-mono text-base font-bold text-white">0x7ffe10</p>
              <p className="mt-1 text-slate-300">
                Guarda o endereço do ponteiro <code>p_x</code>. Dupla indireção <code>**pp_x == 30</code>.
              </p>
            </div>

            <div className="rounded-xl border border-emerald-500/40 bg-emerald-950/25 p-3.5 text-xs">
              <div className="flex items-center justify-between text-[11px] text-emerald-300">
                <span className="font-mono font-bold">End: 0x7ffe10</span>
                <span>int *ptr_idade = &idade</span>
              </div>
              <p className="mt-2 font-mono text-base font-bold text-emerald-200">0x7ffe00</p>
              <p className="mt-1 text-slate-300">
                Armazena o endereço de <code>idade</code>. Ao fazer <code>*ptr_idade = 30;</code>, altera o valor lá em <code>0x7ffe00</code>!
              </p>
            </div>

            <div className="rounded-xl border border-amber-500/40 bg-amber-950/25 p-3.5 text-xs">
              <div className="flex items-center justify-between text-[11px] text-amber-300">
                <span className="font-mono font-bold">End: 0x7ffe00</span>
                <span>int idade (4 bytes)</span>
              </div>
              <p className="mt-2 font-mono text-base font-bold text-amber-200">
                25 → <span className="text-emerald-300">30</span>
              </p>
              <p className="mt-1 text-slate-300">
                Variável original na Stack. Modificada à distância via desreferenciação <code>*ptr_idade</code>.
              </p>
            </div>
          </div>
        )}

        {modoPonteiro === "vetor" && (
          <div className="space-y-2.5">
            <div className="grid grid-cols-5 gap-2">
              {[10, 20, 30, 40, 50].map((val, i) => (
                <div
                  key={i}
                  className="rounded-xl border border-emerald-500/35 bg-slate-900/90 p-2.5 text-center"
                >
                  <p className="font-mono text-[10px] text-slate-400">
                    0x100{i * 4 === 16 ? "10" : i * 4 === 12 ? "0C" : `0${i * 4}`}
                  </p>
                  <p className="my-1 font-mono text-base font-bold text-emerald-300">{val}</p>
                  <p className="font-mono text-[10px] text-sky-300">*(ptr + {i})</p>
                </div>
              ))}
            </div>
            <p className="text-xs text-slate-300">
              💡 <strong>Slide 7 e 10:</strong> Como <code>numeros</code> é um vetor de <code>int</code> (4 bytes cada), cada <code>ptr_num++</code> soma <strong>4 bytes</strong> ao endereço de memória!
            </p>
          </div>
        )}

        {modoPonteiro === "swap" && (
          <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
            <div className="rounded-xl border border-rose-500/40 bg-rose-950/25 p-3.5 text-xs">
              <p className="font-bold text-rose-300">❌ swap_errado(n1, n2) — Passagem por Valor</p>
              <p className="mt-1.5 text-slate-200">
                Cria cópias locais <code>a = 10</code> e <code>b = 20</code>. Troca apenas as cópias e as destrói ao sair da função. Na <code>main</code>, <code>n1</code> continua <code>10</code> e <code>n2</code> continua <code>20</code>!
              </p>
            </div>
            <div className="rounded-xl border border-emerald-500/40 bg-emerald-950/25 p-3.5 text-xs">
              <p className="font-bold text-emerald-300">✅ swap_correto(&n1, &n2) — Passagem por Referência</p>
              <p className="mt-1.5 text-slate-200">
                Recebe os endereços <code>int *ptr_a</code> e <code>int *ptr_b</code>. Ao executar <code>*ptr_a = *ptr_b</code>, altera diretamente os blocos originais da <code>main</code> (<code>n1=20, n2=10</code>)!
              </p>
            </div>
          </div>
        )}
      </div>
    );
  }

  // 2. Visualizador de Alocação Dinâmica (Módulo 2)
  if (idEfetivo.includes("alocacao") || tituloLower.includes("malloc") || tituloLower.includes("alocação")) {
    return (
      <div className="rounded-2xl border border-cyan-500/35 bg-slate-950/90 p-4 shadow-md">
        <span className="mb-3 inline-flex items-center gap-1.5 text-xs font-bold uppercase tracking-wider text-cyan-300">
          <Cpu className="h-4 w-4" />
          Esquema Visual — Alocação Estática vs Dinâmica (&lt;stdlib.h&gt; · Slides 20 a 37)
        </span>
        <div className="grid grid-cols-1 gap-2.5 sm:grid-cols-2 lg:grid-cols-4">
          <div className="rounded-xl border border-amber-500/35 bg-amber-950/20 p-3 text-xs">
            <p className="font-bold text-amber-300">1. malloc(30 * sizeof(char))</p>
            <p className="mt-1 font-mono text-[11px] text-slate-300">[ ? | ? | ? | ... ] → void*</p>
            <p className="mt-1 text-slate-400">Alocação bruta em bytes no Heap (contém lixo de memória). Retorna NULL se falhar.</p>
          </div>
          <div className="rounded-xl border border-emerald-500/35 bg-emerald-950/20 p-3 text-xs">
            <p className="font-bold text-emerald-300">2. calloc(n, sizeof(int))</p>
            <p className="mt-1 font-mono text-[11px] text-emerald-200">[ 0 | 0 | 0 | 0 | 0 ]</p>
            <p className="mt-1 text-slate-400">Alocação limpa: recebe 2 argumentos e inicializa todos os bytes com ZERO.</p>
          </div>
          <div className="rounded-xl border border-sky-500/35 bg-sky-950/20 p-3 text-xs">
            <p className="font-bold text-sky-300">3. realloc(texto, 30)</p>
            <p className="mt-1 font-mono text-[11px] text-sky-200">&quot;Ola, mundo!&quot; → +15B</p>
            <p className="mt-1 text-slate-400">Redimensiona preservando os dados; pode mover o bloco para novo endereço.</p>
          </div>
          <div className="rounded-xl border border-rose-500/35 bg-rose-950/20 p-3 text-xs">
            <p className="font-bold text-rose-300">4. free(ptr) Obrigatório</p>
            <p className="mt-1 font-mono text-[11px] text-rose-200">Heap Liberado ✔</p>
            <p className="mt-1 text-slate-400">Regra de Ouro: todo malloc/calloc/realloc exige free() para evitar Memory Leak.</p>
          </div>
        </div>
      </div>
    );
  }

  // 3. Visualizador de Matrizes e Triângulo de Pascal (Módulo 3)
  if (idEfetivo.includes("matriz") || tituloLower.includes("matriz") || tituloLower.includes("pascal")) {
    const matrizPascal = [
      [1, 0, 0, 0, 0],
      [1, 1, 0, 0, 0],
      [1, 2, 1, 0, 0],
      [1, 3, 3, 1, 0],
      [1, 4, 6, 4, 1],
    ];
    return (
      <div className="rounded-2xl border border-violet-500/35 bg-slate-950/90 p-4 shadow-md">
        <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
          <span className="text-xs font-bold uppercase tracking-wider text-violet-300">
            Visualizador dos 3 Passos do Triângulo de Pascal em Matriz C (Slide 15)
          </span>
          <div className="flex gap-1.5">
            {[
              { p: 0, t: "Passo 1: Zerar Matriz" },
              { p: 1, t: "Passo 2: Coluna 0 = 1" },
              { p: 2, t: "Passo 3: a[i-1][j-1] + a[i-1][j]" },
            ].map((b) => (
              <button
                key={b.p}
                type="button"
                onClick={() => setPassoPascal(b.p)}
                className={`rounded-lg border px-2.5 py-1 text-xs font-semibold ${
                  passoPascal === b.p
                    ? "border-violet-400 bg-violet-500/25 text-violet-100"
                    : "border-slate-700 bg-slate-900 text-slate-300"
                }`}
              >
                {b.t}
              </button>
            ))}
          </div>
        </div>

        <div className="flex flex-wrap items-center gap-6">
          <div className="inline-grid grid-cols-5 gap-1.5 rounded-xl border border-slate-800 bg-slate-900 p-3">
            {matrizPascal.map((linha, i) =>
              linha.map((val, j) => {
                const valorExibido =
                  passoPascal === 0 ? 0 : passoPascal === 1 ? (j === 0 ? 1 : 0) : val;
                const ativo =
                  (passoPascal === 1 && j === 0) ||
                  (passoPascal === 2 && j <= i);
                return (
                  <div
                    key={`${i}-${j}`}
                    className={`flex h-9 w-11 items-center justify-center rounded-lg border font-mono text-xs font-bold ${
                      ativo
                        ? "border-emerald-500/50 bg-emerald-500/20 text-emerald-200"
                        : "border-slate-800 bg-slate-950/60 text-slate-500"
                    }`}
                  >
                    {valorExibido}
                  </div>
                );
              })
            )}
          </div>
          <div className="max-w-md space-y-1.5 text-xs text-slate-300">
            <p className="font-semibold text-violet-200">
              Como a Matriz <code>a[i][j]</code> é preenchida em C:
            </p>
            <p>1️⃣ <strong>Passo 1:</strong> Constrói matriz <code>n x n</code> de zeros.</p>
            <p>2️⃣ <strong>Passo 2:</strong> Se <code>j == 0</code>, atribui <code>a[i][0] = 1</code>.</p>
            <p>
              3️⃣ <strong>Passo 3:</strong> Para <code>i = 1..n-1</code> e <code>j = 1..i</code>, calcula{" "}
              <code className="text-emerald-300">a[i][j] = a[i-1][j-1] + a[i-1][j]</code>.
            </p>
          </div>
        </div>
      </div>
    );
  }

  // 4. Simulador Visual Passo a Passo dos Algoritmos de Ordenação (Módulos 5, 6 e 7)
  const listaPassos =
    algOrdenacao === "insertion"
      ? PASSOS_INSERTION
      : algOrdenacao === "bubble"
      ? PASSOS_BUBBLE
      : PASSOS_SELECTION;
  const passoSeguro = Math.min(passoOrd, listaPassos.length - 1);
  const itemAtual = listaPassos[passoSeguro];

  return (
    <div className="rounded-2xl border border-emerald-500/35 bg-slate-950/90 p-4 shadow-md">
      <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
        <span className="inline-flex items-center gap-1.5 text-xs font-bold uppercase tracking-wider text-emerald-300">
          <Play className="h-4 w-4" />
          Simulador Visual Passo a Passo — Vetor dos Slides [23, 4, 67, -8, 21]
        </span>
        <div className="flex flex-wrap gap-1.5">
          {[
            { id: "insertion", nome: "Insertion Sort" },
            { id: "bubble", nome: "Bubble Sort" },
            { id: "selection", nome: "Selection Sort" },
            { id: "merge", nome: "Merge Sort (Árvore)" },
          ].map((alg) => (
            <button
              key={alg.id}
              type="button"
              onClick={() => {
                setAlgOrdenacao(alg.id as "insertion" | "bubble" | "selection" | "merge");
                setPassoOrd(0);
              }}
              className={`rounded-lg border px-2.5 py-1 text-xs font-semibold transition ${
                algOrdenacao === alg.id
                  ? "border-emerald-400 bg-emerald-500/20 text-emerald-200"
                  : "border-slate-700 bg-slate-900 text-slate-300 hover:border-slate-500"
              }`}
            >
              {alg.nome}
            </button>
          ))}
        </div>
      </div>

      {algOrdenacao === "merge" ? (
        <div className="space-y-2.5 text-xs">
          <div className="grid grid-cols-1 gap-2 sm:grid-cols-3">
            <div className="rounded-xl border border-sky-500/35 bg-sky-950/20 p-3">
              <p className="font-bold text-sky-300">1. Divisão (mergeSort — Slide 15)</p>
              <p className="mt-1 font-mono text-slate-200">[23, 4, 67, -8, 90, 54, 21]</p>
              <p className="mt-1 text-slate-400">
                Divide ao meio recursivamente até obter 7 arrays unitários: [23] [4] [67] [-8] [90] [54] [21].
              </p>
            </div>
            <div className="rounded-xl border border-amber-500/35 bg-amber-950/20 p-3">
              <p className="font-bold text-amber-300">2. Intercalação Parcial (Slide 14 e 16)</p>
              <p className="mt-1 font-mono text-amber-200">Esq: [-8, 4, 23, 67] | Dir: [21, 54, 90]</p>
              <p className="mt-1 text-slate-400">
                Usa ponteiros <code>p1 = inicio</code> e <code>p2 = meio + 1</code> comparando o menor elemento de cada metade.
              </p>
            </div>
            <div className="rounded-xl border border-emerald-500/35 bg-emerald-950/20 p-3">
              <p className="font-bold text-emerald-300">3. Array Auxiliar temp (malloc — Slide 13)</p>
              <p className="mt-1 font-mono text-emerald-200">[-8, 4, 21, 23, 54, 67, 90]</p>
              <p className="mt-1 text-slate-400">
                Copia de <code>temp</code> para <code>V</code> e libera memória com <code>free(temp)</code>. Garantido O(N log N)!
              </p>
            </div>
          </div>
        </div>
      ) : (
        <div className="space-y-3">
          <div className="flex items-center justify-between">
            <p className="text-xs font-bold text-amber-300">{itemAtual.etapa}</p>
            <div className="flex items-center gap-1.5">
              <button
                type="button"
                disabled={passoSeguro <= 0}
                onClick={() => setPassoOrd((p) => Math.max(0, p - 1))}
                className="inline-flex items-center gap-1 rounded-lg border border-slate-700 bg-slate-900 px-2.5 py-1 text-xs text-slate-200 hover:bg-slate-800 disabled:opacity-35"
              >
                <ChevronLeft className="h-3.5 w-3.5" />
                Anterior
              </button>
              <span className="text-xs text-slate-400">
                Passo {passoSeguro + 1} / {listaPassos.length}
              </span>
              <button
                type="button"
                disabled={passoSeguro >= listaPassos.length - 1}
                onClick={() => setPassoOrd((p) => Math.min(listaPassos.length - 1, p + 1))}
                className="inline-flex items-center gap-1 rounded-lg bg-emerald-500 px-2.5 py-1 text-xs font-bold text-slate-950 hover:bg-emerald-400 disabled:opacity-35"
              >
                Próximo
                <ChevronRight className="h-3.5 w-3.5" />
              </button>
            </div>
          </div>

          <div className="grid grid-cols-5 gap-2">
            {itemAtual.vetor.map((valor, idx) => {
              const ehDestaque =
                "destaqueIdx" in itemAtual
                  ? itemAtual.destaqueIdx === idx
                  : itemAtual.comparados.includes(idx);
              return (
                <div
                  key={idx}
                  className={`rounded-xl border p-3 text-center transition-all ${
                    ehDestaque
                      ? "border-amber-400 bg-amber-500/25 text-amber-100 ring-2 ring-amber-400/40"
                      : "border-slate-700 bg-slate-900/90 text-slate-100"
                  }`}
                >
                  <p className="font-mono text-[10px] text-slate-400">V[{idx}]</p>
                  <p className="mt-0.5 font-mono text-lg font-extrabold">{valor}</p>
                </div>
              );
            })}
          </div>

          <p className="rounded-xl border border-slate-800 bg-slate-900/70 px-3.5 py-2 text-xs text-slate-200">
            {itemAtual.legenda}
          </p>
        </div>
      )}
    </div>
  );
}

