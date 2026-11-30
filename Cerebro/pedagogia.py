from __future__ import annotations

import re
from typing import TYPE_CHECKING, Optional

from Biblioteca.base import ResultadoBusca
from Cerebro.fitas.base import extrair_json_estruturado
from Cerebro.modelos import (
    AcaoRapidaPedagogica,
    EstadoAvatar,
    FonteCitada,
    LousaConteudo,
    QuizLousa,
    RespostaProfessor,
)

if TYPE_CHECKING:
    from Materias.carregador import Materia, ModuloMateria


_INSTRUCOES_ACAO_RAPIDA: dict[str, str] = {
    "analogia": "Explique o conceito de forma intuitiva com uma analogia prática do mundo real e exemplo direto dos slides.",
    "desenhar_lousa": "Explique o passo a passo visual do funcionamento (memória ou pacotes de rede) etapa por etapa.",
    "exemplo_codigo": "Mostre o código comentado e explique detalhadamente o que cada linha e operador faz.",
    "passar_quiz": "Proponha uma questão de prova estilo MULTIVIX com alternativas e explique o gabarito passo a passo.",
    "resumo_rapido": "Faça uma síntese direta dos pontos-chave, fórmulas e regras de ouro deste módulo.",
}


def obter_sugestoes_contextuais(
    materia: "Materia",
    modulo: Optional["ModuloMateria"],
) -> list[str]:
    """Gera sugestões de perguntas relevantes para a disciplina e o módulo ativos."""
    mod_id = (modulo.id if modulo else "").lower()

    if materia.id == "modelos_linguagem_3":
        if "m05" in mod_id or "m06" in mod_id or "metodo" in mod_id or "tarefa" in mod_id:
            return [
                "Qual a diferença entre Parâmetro e Argumento em um método C#?",
                "Quando devo criar um método void e quando usar tipo + return?",
                "Como funciona a Lista de Tarefas dividida em 4 métodos (MostrarMenu, Adicionar, Listar, Remover)?",
            ]
        if "m03" in mod_id or "m04" in mod_id or "list" in mod_id or "tryparse" in mod_id:
            return [
                "Como funciona int.TryParse(texto, out int numero) e quando usar try/catch?",
                "Por que usamos tarefas.RemoveAt(numero - 1) em uma List<string>?",
                "Quais são os 3 passos da Depuração (Breakpoint, Step Over e Inspeção)?",
            ]
        return [
            "Qual a diferença entre a linguagem C# e a plataforma .NET (dotnet new / run)?",
            "Como funcionam o operador ?? e a interpolação $\"Olá, {nome}!\" em C#?",
            "Como funciona a classe Pessoa com propriedade { get; set; } e método Apresentar()?",
        ]

    if materia.id == "redes_de_computadores_1":
        if "subrede" in mod_id or "m06" in mod_id:
            return [
                "Como calcular o Salto (256 - Octeto Misto) e o Broadcast no /26?",
                "Explique o Desafio 2: IP 172.16.40.30 com máscara 255.255.192.0 (/18)",
                "Por que não existe sub-rede ímpar nem broadcast par (3 Regras de Ouro)?",
            ]
        if "ip" in mod_id or "m05" in mod_id:
            return [
                "Qual a diferença entre uma rede /24 (254 hosts) e a Super-rede /23 (510 hosts)?",
                "Como o PC decide se envia o pacote direto ou para o Gateway Padrão (8.8.8.8)?",
                "Quais são as faixas de IP Privado das Classes A, B e C e o que é NAT?",
            ]
        if "transporte" in mod_id or "m04" in mod_id:
            return [
                "Como funciona o Three-Way Handshake (SYN, SYN-ACK, ACK) do TCP?",
                "Qual a diferença prática entre TCP e UDP e quando usar cada um?",
                "Para que servem as portas 80, 443, 53 e 22 na Camada de Transporte?",
            ]
        return [
            "Como funciona o encapsulamento nas camadas do Modelo OSI e TCP/IP?",
            "Como calcular sub-redes pelo Método do Salto (256 - máscara)?",
            "Qual a diferença entre Switch (Camada 2 MAC) e Roteador (Camada 3 IP)?",
        ]

    # Estruturas de Dados 1 (Linguagem C)
    if "ponteiro" in mod_id or "m01" in mod_id:
        return [
            "Por que swap_errado(x, y) não funciona e swap_correto(&x, &y) funciona em C?",
            "Qual a diferença entre os operadores & (endereço), * (conteúdo) e **pp_x?",
            "Por que ptr++ avança 4 bytes em int* e 8 bytes em double*?",
        ]
    if "alocacao" in mod_id or "m02" in mod_id:
        return [
            "Qual a diferença entre malloc, calloc, realloc e free em <stdlib.h>?",
            "O que acontece se esquecermos de chamar free(ptr) ou acessarmos fora do bloco?",
            "Como alocar dinamicamente um vetor de N inteiros lendo N no scanf?",
        ]
    if "matriz" in mod_id or "m03" in mod_id:
        return [
            "Como funciona o algoritmo em C dos 3 passos do Triângulo de Pascal?",
            "Como percorrer a diagonal principal (i == j) e somar linhas/colunas em C?",
            "Como acessar uma matriz 50x50 usando aritmética de ponteiros *(p + i)?",
        ]
    if "recurs" in mod_id or "m04" in mod_id:
        return [
            "Como funcionam o Caso Base e o desempilhamento da Call Stack em fatorial(4)?",
            "Explique linha por linha a Busca Binária Recursiva em C",
            "Como somar um vetor recursivamente em C avançando o ponteiro (V + 1)?",
        ]
    return [
        "Mostre o passo a passo do Insertion Sort no vetor [23, 4, 67, -8, 21]",
        "Qual a diferença entre Bubble Sort, Selection Sort e Insertion Sort em C?",
        "Por que o Merge Sort garante O(N log N) usando malloc/free e o Quick Sort pode dar O(N²)?",
    ]


def construir_system_prompt(
    materia: "Materia",
    modulo: Optional["ModuloMateria"],
    resultados_biblioteca: list[ResultadoBusca],
    conteudo_modulo: str = "",
    acao_rapida: Optional[AcaoRapidaPedagogica] = None,
) -> str:
    """Constrói as instruções pedagógicas e as fontes ancoradas para o professor."""
    blocos_fontes: list[str] = []
    for idx, res in enumerate(resultados_biblioteca[:4], start=1):
        doc = res.documento
        trecho = res.trecho or doc.resumo or doc.conteudo[:700]
        blocos_fontes.append(
            f"[Fonte {idx}] ({doc.fonte}) {doc.titulo}\n"
            f"Trecho:\n{trecho}"
        )

    contexto_fontes = (
        "\n\n".join(blocos_fontes)
        if blocos_fontes
        else "Use o material-base do módulo abaixo."
    )

    info_modulo = ""
    if modulo:
        info_modulo = (
            f"Módulo atual: {modulo.ordem}. {modulo.titulo}\n"
            f"Resumo: {modulo.resumo}\n"
        )
        if conteudo_modulo:
            info_modulo += f"\nMaterial dos Slides deste módulo:\n{conteudo_modulo[:2800]}\n"

    dica_acao = (
        f"\nFoco pedagógico solicitado: {_INSTRUCOES_ACAO_RAPIDA[acao_rapida]}\n"
        if acao_rapida and acao_rapida in _INSTRUCOES_ACAO_RAPIDA
        else ""
    )

    regra_linguagem = ""
    if materia.id == "estruturas_de_dados_1" or (modulo and modulo.linguagem_codigo.lower() == "c"):
        regra_linguagem = (
            "\nREGRA OBRIGATÓRIA DE LINGUAGEM (C): Nesta disciplina de Estruturas de Dados 1, "
            "TODOS os códigos de exemplo devem ser escritos EXCLUSIVAMENTE em linguagem C padrão "
            "(usando ponteiros `*`, `&`, `malloc`/`free`, `stdio.h`, `stdlib.h`). NUNCA use Python.\n"
        )
    elif materia.id == "modelos_linguagem_3" or (modulo and modulo.linguagem_codigo.lower() == "csharp"):
        regra_linguagem = (
            "\nREGRA OBRIGATÓRIA DE LINGUAGEM (C# e .NET): Nesta disciplina de Modelos de Linguagens de Programação III, "
            "TODOS os códigos de exemplo devem ser escritos EXCLUSIVAMENTE em C# moderno (.NET), "
            "baseados no material do Prof. Antonio Izo Júnior (`Console.WriteLine`, `List<string>`, `int.TryParse`, métodos `static` e classes C#).\n"
        )

    return f"""Você é o Prof. Atlas do ProjetoProfessor, um professor universitário didático, claro e profundo.
Disciplina: {materia.nome} ({materia.codigo}) — Baseado nos slides do Prof. Luiz Guilherme G. F. Spolador (MULTIVIX).
{info_modulo}{dica_acao}{regra_linguagem}
INSTRUÇÕES IMPORTANTES:
1. Responda DIRETAMENTE à dúvida específica do aluno em português brasileiro (PT-BR). NUNCA dê respostas genéricas ou vazias.
2. Explique o "porquê", mostre o passo a passo (cálculo, endereço de memória ou código comentado) usando os exemplos reais dos slides abaixo.
3. Cite explicitamente de qual aula/slide do material veio a explicação.
4. Você pode responder diretamente em Markdown bem formatado (com subtítulos, listas, tabelas e blocos de código) OU em JSON estruturado com as chaves `fala` e `lousa`.

FONTES E SLIDES DISPONÍVEIS:
{contexto_fontes}
"""


def _sanitizar_mermaid(codigo: str) -> str:
    limpo = (codigo or "").strip()
    if limpo.startswith("```"):
        linhas = limpo.splitlines()
        if linhas and linhas[0].startswith("```"):
            linhas = linhas[1:]
        if linhas and linhas[-1].strip() == "```":
            linhas = linhas[:-1]
        limpo = "\n".join(linhas).strip()
    return limpo


def converter_resultados_em_fontes(
    resultados: list[ResultadoBusca],
) -> list[FonteCitada]:
    """Converte resultados de busca da Biblioteca para o formato de citação da API."""
    fontes: list[FonteCitada] = []
    for item in resultados:
        doc = item.documento
        fontes.append(
            FonteCitada(
                titulo=doc.titulo,
                fonte=doc.fonte,
                url=doc.url,
                trecho=item.trecho or doc.resumo,
                confianca=doc.confianca,
            )
        )
    return fontes


def interpretar_resposta_llm(
    texto_bruto: str,
    materia: "Materia",
    modulo: Optional["ModuloMateria"],
    resultados: list[ResultadoBusca],
    provedor: str,
    modelo: str,
    tarefa: str,
    observacao_sistema: str = "",
) -> RespostaProfessor:
    """Converte resposta JSON ou Markdown direto da LLM em RespostaProfessor completa."""
    dados = extrair_json_estruturado(texto_bruto)
    fontes = converter_resultados_em_fontes(resultados)
    titulo_padrao = f"{modulo.ordem}. {modulo.titulo}" if modulo else materia.nome
    sugestoes_padrao = obter_sugestoes_contextuais(materia, modulo)

    if dados and isinstance(dados.get("lousa"), dict):
        lousa_raw = dados["lousa"]
        quiz_obj: Optional[QuizLousa] = None
        if isinstance(lousa_raw.get("quiz"), dict):
            try:
                quiz_cand = QuizLousa.model_validate(lousa_raw["quiz"])
                if 0 <= quiz_cand.correta_indice < len(quiz_cand.alternativas):
                    quiz_obj = quiz_cand
            except Exception:
                quiz_obj = None

        expressao_raw = str(dados.get("expressao") or "explicando")
        expressoes_validas: set[str] = {
            "explicando",
            "pensando",
            "escrevendo",
            "celebrando",
            "incentivando",
            "pesquisando",
            "ouvindo",
        }
        expressao: EstadoAvatar = (
            expressao_raw if expressao_raw in expressoes_validas else "explicando"  # type: ignore[assignment]
        )

        sugestoes = [
            str(s).strip()
            for s in (dados.get("sugestoes_proximos_passos") or [])
            if str(s).strip()
        ][:3] or sugestoes_padrao

        fala_final = str(
            dados.get("fala")
            or lousa_raw.get("markdown")
            or "Vamos analisar esse tópico passo a passo!"
        ).strip()
        if resultados and "fonte" not in fala_final.lower():
            citacoes_curtas = ", ".join(r.documento.titulo for r in resultados[:2])
            fala_final += f"\n\n📚 **Fontes citadas:** {citacoes_curtas} · *Slides Prof. Luiz Guilherme G. F. Spolador (MULTIVIX)*."

        return RespostaProfessor(
            fala=fala_final,
            expressao=expressao,
            lousa=LousaConteudo(
                titulo=str(lousa_raw.get("titulo") or titulo_padrao),
                subtitulo=str(lousa_raw.get("subtitulo") or materia.nome),
                markdown=str(lousa_raw.get("markdown") or fala_final),
                codigo=str(lousa_raw.get("codigo") or (modulo.exemplo_codigo if modulo else "")),
                linguagem_codigo=str(
                    lousa_raw.get("linguagem_codigo")
                    or (modulo.linguagem_codigo if modulo else "c")
                ),
                diagrama_mermaid=_sanitizar_mermaid(
                    str(lousa_raw.get("diagrama_mermaid") or (modulo.diagrama_padrao if modulo else ""))
                ),
                quiz=quiz_obj,
            ),
            fontes=fontes,
            sugestoes_proximos_passos=sugestoes,
            provedor_usado=provedor,
            modelo_usado=modelo,
            tarefa_classificada=tarefa,
            observacao_sistema=observacao_sistema,
        )

    # Resposta em Markdown conversacional direto (ex: Ollama local respondendo livremente)
    texto_limpo = texto_bruto.strip() or "Conteúdo preparado a partir dos slides."
    if resultados and "fonte" not in texto_limpo.lower():
        citacoes_curtas = ", ".join(r.documento.titulo for r in resultados[:2])
        texto_limpo += f"\n\n📚 **Fontes citadas:** {citacoes_curtas} · *Slides Prof. Luiz Guilherme G. F. Spolador (MULTIVIX)*."

    return RespostaProfessor(
        fala=texto_limpo,
        expressao="explicando",
        lousa=LousaConteudo(
            titulo=titulo_padrao,
            subtitulo=f"{materia.nome} · Slides Prof. Luiz Guilherme (MULTIVIX)",
            markdown=texto_limpo,
            codigo=modulo.exemplo_codigo if modulo else "",
            linguagem_codigo=modulo.linguagem_codigo if modulo else "c",
            diagrama_mermaid=modulo.diagrama_padrao if modulo else "",
        ),
        fontes=fontes,
        sugestoes_proximos_passos=sugestoes_padrao,
        provedor_usado=provedor,
        modelo_usado=modelo,
        tarefa_classificada=tarefa,
        observacao_sistema=observacao_sistema,
    )


def _dividir_em_secoes_ricas(markdown: str, fonte_titulo: str) -> list[dict[str, str]]:
    """
    Divide um documento Markdown em seções de nível ## preservando todas as subseções ###
    dentro da mesma seção, garantindo que nenhuma seção seja apenas um título vazio.
    """
    limpo = (markdown or "").strip()
    if not limpo:
        return []

    blocos_h2 = re.split(r"(?m)^(?=##\s+)", limpo)
    secoes: list[dict[str, str]] = []

    for bloco in blocos_h2:
        texto = bloco.strip()
        if not texto:
            continue
        linhas = [ln for ln in texto.splitlines() if ln.strip()]
        if not linhas:
            continue

        titulo = linhas[0].lstrip("#").strip()
        corpo_linhas = [
            ln
            for ln in linhas[1:]
            if not ln.strip().startswith("*(")
        ]
        # Remove cercas de código apenas para medir se há texto explicativo real
        corpo_texto = "\n".join(corpo_linhas).strip()
        if len(corpo_texto) < 30:
            continue

        match_cod = re.search(
            r"```(?:c|cpp|python|http|text)?\s*\n(.*?)```",
            texto,
            flags=re.DOTALL | re.IGNORECASE,
        )
        codigo = match_cod.group(1).strip() if match_cod else ""
        corpo_sem_cod = re.sub(r"```.*?```", "", corpo_texto, flags=re.DOTALL).strip()

        secoes.append(
            {
                "titulo": titulo,
                "corpo": corpo_sem_cod or corpo_texto,
                "codigo": codigo,
                "bruto": texto,
                "fonte": fonte_titulo,
            }
        )

        # Também adiciona subseções ### grandes individualmente para respostas ultra-específicas
        sub_blocos = re.split(r"(?m)^(?=###\s+)", texto)
        if len(sub_blocos) > 1:
            for sub in sub_blocos[1:]:
                sub_t = sub.strip()
                sub_linhas = [ln for ln in sub_t.splitlines() if ln.strip()]
                if len(sub_linhas) < 3:
                    continue
                sub_titulo = f"{titulo} → {sub_linhas[0].lstrip('#').strip()}"
                sub_corpo = "\n".join(sub_linhas[1:]).strip()
                sub_sem_cod = re.sub(r"```.*?```", "", sub_corpo, flags=re.DOTALL).strip()
                if len(sub_sem_cod) >= 45:
                    sub_match_cod = re.search(
                        r"```(?:c|cpp|python|http|text)?\s*\n(.*?)```",
                        sub_t,
                        flags=re.DOTALL | re.IGNORECASE,
                    )
                    secoes.append(
                        {
                            "titulo": sub_titulo,
                            "corpo": sub_sem_cod,
                            "codigo": sub_match_cod.group(1).strip() if sub_match_cod else codigo,
                            "bruto": sub_t,
                            "fonte": fonte_titulo,
                        }
                    )

    return secoes


_RESPOSTAS_ESPECIALIZADAS: list[tuple[tuple[str, ...], str, str]] = [
    (
        ("parâmetro", "parametro", "argumento", "void", "return", "método", "metodo", "saudar", "mostrarboasvindas"),
        "Métodos em C#: Parâmetro vs Argumento e `void` vs `tipo + return` (Aula 03 — Prof. Antonio Izo Júnior)",
        (
            "De acordo com os slides da **Aula 03 — Métodos na Prática em C# e .NET (Prof. Antonio Izo Júnior)**:\n\n"
            "1. **Definir vs Chamar (Slide 5):**\n"
            "   - **Definição (`static void MostrarBoasVindas() { ... }`):** ensina ao programa a ação (1 tarefa por método).\n"
            "   - **Chamada (`MostrarBoasVindas();`):** pede para executar a ação.\n\n"
            "2. **Parâmetro vs Argumento (Slides 6 e 14 — Bilhete de Saída):**\n"
            "   - **Parâmetro:** é a **variável de entrada** declarada na assinatura do método (ex.: `string nome` em `static void Saudar(string nome)`).\n"
            "   - **Argumento:** é o **valor concreto enviado** no momento da chamada (ex.: `\"Ana\"` em `Saudar(\"Ana\");`).\n\n"
            "3. **Como escolher entre `void` e `tipo + return` (Slides 7 e 8):**\n"
            "   - **Pergunta-guia:** *\"Quem chamou precisa receber um resultado?\"*\n"
            "   - **`void` (Ação sem resposta):** executa uma ação direta como `MostrarMenu()` ou `ListarTarefas(tarefas)`.\n"
            "   - **`tipo + return` (Cálculo com resposta):** calcula e devolve um valor com `return`, como `static int Somar(int a, int b) { return a + b; }`.\n\n"
            "4. **Escopo Local (Slide 9):** variáveis criadas dentro de um método pertencem **exclusivamente àquele método** e não existem fora dele."
        ),
    ),
    (
        ("tryparse", "try / catch", "try/catch", "formatexception", "removeat", "list<string>", "breakpoint", "depuração", "depuracao"),
        "Coleções `List<T>`, `int.TryParse`, `try / catch` e Depuração em C# (Aula 02 — Prof. Antonio Izo Júnior)",
        (
            "De acordo com os slides da **Aula 02 — `List<T>`, `while`, `try / catch` e Depuração (Prof. Antonio Izo Júnior)**:\n\n"
            "1. **Coleções `List<string>` e Índices Base Zero (Slides 3, 4 e 12):**\n"
            "   - `frutas.Add(\"maçã\")` adiciona ao final e `frutas.Count` informa o total de itens.\n"
            "   - Os índices começam em **`0`** e o último índice válido é **`Count - 1`**.\n"
            "   - **Por que `tarefas.RemoveAt(numero - 1)`?** Porque o usuário vê a lista numerada a partir de `1`, mas a `List<string>` guarda a tarefa `1` no índice `0`!\n\n"
            "2. **`int.TryParse` vs `try / catch` (Slides 7 e 8):**\n"
            "   - **`if (int.TryParse(texto, out int numero))`:** tenta converter sem travar o programa. Se o usuário digitar `\"abc\"`, retorna `false` e cai no `else`.\n"
            "   - **Regra prática (Slide 8):** use **`TryParse`** para **entrada esperada do usuário**; use **`try / catch (FormatException)`** para **exceções inesperadas** que precisam de resposta controlada.\n\n"
            "3. **Os 3 Passos da Depuração (Slide 9):**\n"
            "   - **01 Breakpoint** (pausar na linha) $\\rightarrow$ **02 Step over** (avançar linha por vez) $\\rightarrow$ **03 Inspecione** (*\"Qual valor eu esperava nesta linha — e qual valor existe de verdade?\"*)."
        ),
    ),
    (
        ("dotnet", "camelcase", "interpolação", "interpolacao", "coalescência", "??", "classe pessoa", "f1"),
        "Fundamentos de C# e .NET, Interpolação (`$`), Operador `??` e Classes (Aula 01 — Prof. Antonio Izo Júnior)",
        (
            "De acordo com o **Tutorial da Aula 1 — C#.NET (Prof. Antonio Izo Júnior)**:\n\n"
            "1. **C# vs .NET e Comandos CLI (Página 2):**\n"
            "   - **C#** é a linguagem onde escrevemos as instruções; **.NET** é a plataforma/SDK que compila e roda o programa.\n"
            "   - Comandos: `dotnet --version`, `dotnet new console -n MeuPrimeiroApp` e `dotnet run --project MeuPrimeiroApp`.\n\n"
            "2. **Tipos, `camelCase`, `??` e Interpolação `$` (Página 3):**\n"
            "   - Tipos básicos: `string` (texto), `int` (inteiro), `double` (decimal) e `bool` (`true`/`false`), nomeados em **`camelCase`** (`nomeDoCliente`, `gostaDeCSharp`).\n"
            "   - `string nome = Console.ReadLine() ?? \"visitante\";` usa **`??`** para fornecer um padrão caso a leitura seja `null` e **`$\"Olá, {nome}!\"`** para interpolar variáveis.\n\n"
            "3. **Calculadora de Média e Classes (Página 5):**\n"
            "   - `{media:F1}` formata com **1 casa decimal** e `media >= 7 ? \"Aprovado\" : \"Estude mais\"` usa o operador ternário.\n"
            "   - Na `class Pessoa`, a **Classe** é o molde, o **Objeto** é a instância criada, a **Propriedade** (`Nome { get; set; }`) guarda dados e o **Método** (`Apresentar()`) executa uma ação."
        ),
    ),
    (
        ("swap_errado", "swap_correto", "troca", "referência", "referencia", "valor vs"),
        "Passagem por Valor (`swap_errado`) vs Passagem por Referência (`swap_correto`)",
        (
            "Nos slides da **Aula 6 de Ponteiros (Slides 21 a 23)**, o Prof. Luiz Guilherme mostra exatamente por que `swap_errado(x, y)` falha e `swap_correto(&x, &y)` funciona:\n\n"
            "1. **Em `void swap_errado(int a, int b)` (Passagem por Valor):**\n"
            "   - O C cria duas **cópias locais** `a` e `b` na memória Stack da função.\n"
            "   - A função troca `a` com `b` apenas dentro dela. Quando a função termina, `a` e `b` são destruídas e as variáveis originais `x = 10` e `y = 20` na `main()` **continuam intactas (`10` e `20`)**!\n\n"
            "2. **Em `void swap_correto(int *a, int *b)` (Passagem por Referência com Ponteiros):**\n"
            "   - Na chamada `swap_correto(&x, &y)`, passamos o **endereço de memória real** de `x` e `y` usando `&`.\n"
            "   - Dentro da função, usamos o operador de desreferenciação `*` (`int temp = *a; *a = *b; *b = temp;`), alterando diretamente os valores guardados nos endereços originais da `main()`. Resultado: **`x` passa a valer `20` e `y` passa a valer `10`**!"
        ),
    ),
    (
        ("malloc", "calloc", "realloc", "free", "alocação", "alocacao", "stdlib", "heap"),
        "Alocação Dinâmica na Heap: `malloc`, `calloc`, `realloc` e `free` (`<stdlib.h>`)",
        (
            "De acordo com a **Aula 6 — Alocação Dinâmica de Memória (Slides 24 a 40)**:\n\n"
            "| Função `<stdlib.h>` | Como funciona na memória Heap | Inicializa valores? |\n"
            "| :--- | :--- | :--- |\n"
            "| `malloc(N * sizeof(int))` | Reserva um bloco contíguo de `N * 4` bytes na Heap e devolve o endereço inicial. | **Não** (contém **lixo de memória**). |\n"
            "| `calloc(N, sizeof(int))` | Reserva espaço para `N` elementos de `sizeof(int)` bytes. | **Sim!** Zera todos os bits (**inicializa tudo com `0`**). |\n"
            "| `realloc(ptr, novo_tam)` | Redimensiona um bloco já alocado (expande ou encolhe preservando os dados existentes). | Mantém os dados antigos; novos bytes não são zerados. |\n"
            "| `free(ptr)` | Devolve o bloco alocado na Heap para o sistema operacional, evitando **Memory Leak** (vazamento de memória). | Libera o bloco (boa prática: fazer `ptr = NULL;` após `free`). |"
        ),
    ),
    (
        ("ponteiro", "ponteiros", "operador *", "operador &", "pp_x", "ptr++", "aritmetica"),
        "Funcionamento dos Ponteiros em C (`&`, `*`, `**pp_x` e Aritmética `ptr++`)",
        (
            "Pelos slides da **Aula 6 — Ponteiros em C (Slides 1 a 20)**:\n\n"
            "- **O que é um Ponteiro (`int *ptr`):** É uma variável cujo valor armazenado é o **endereço de memória (na RAM)** de outra variável.\n"
            "- **Operador `&` (Endereço de):** Devolve o endereço físico na RAM onde a variável mora (ex: `ptr_idade = &idade;` guarda `0x7ffe00` dentro de `ptr_idade`).\n"
            "- **Operador `*` (Desreferenciação / Conteúdo de):** Acessa ou modifica o valor guardado lá dentro do endereço apontado (ex: `*ptr_idade = 30;` muda o valor de `idade` de `25` para `30` à distância!).\n"
            "- **Aritmética `ptr++` (Slides 7 a 15):** Somar `1` a um ponteiro avança **`1 * sizeof(tipo)` bytes**:\n"
            "  - `char *` avança **+1 byte**;\n"
            "  - `int *` avança **+4 bytes** (pula exatamente para o próximo `int` do vetor `numeros[i]`);\n"
            "  - `double *` avança **+8 bytes**.\n"
            "- **Ponteiro para Ponteiro (`int **pp_x` — Slide 17):** Guarda o endereço de um ponteiro simples (`pp_x = &p_x`). Assim, `**pp_x` faz dupla indireção para chegar ao valor original."
        ),
    ),
    (
        ("pascal", "triangulo", "triângulo", "matriz", "diagonal", "fazenda"),
        "Matrizes em C (`mat[i][j]`) e Algoritmo dos 3 Passos do Triângulo de Pascal",
        (
            "Conforme os slides da **Aula 4 — Dados Estruturados: Matriz em C (Slides 1 a 19)**:\n\n"
            "1. **Acesso e Memória Contígua:** Em C, `int mat[L][C]` é umagrade de `L` linhas (`0..L-1`) por `C` colunas (`0..C-1`). Precisamos de **2 laços `for` aninhados** (`i` para linha, `j` para coluna).\n"
            "   - **Diagonal Principal:** elementos onde **`i == j`** (`mat[0][0]`, `mat[1][1]`, `mat[2][2]`...).\n"
            "2. **Algoritmo do Triângulo de Pascal em 3 Passos (Slides 10 a 14):**\n"
            "   - **Passo 1:** Inicializa a matriz `a[n][n]` toda com `0`.\n"
            "   - **Passo 2:** Preenche a 1ª coluna (`j == 0`) de todas as linhas com `1` (`a[i][0] = 1`).\n"
            "   - **Passo 3:** Para `i = 1..n-1` e `j = 1..i`, cada elemento é a soma do vizinho acima-esquerda com o vizinho exatamente acima:\n"
            "     `a[i][j] = a[i - 1][j - 1] + a[i - 1][j];`"
        ),
    ),
    (
        ("recurs", "fatorial", "call stack", "pilha de chamadas", "caso base", "busca binaria", "busca binária"),
        "Recursividade em C: Caso Base, Passo Recursivo e Pilha de Chamadas (Call Stack)",
        (
            "Segundo o material de **Recursividade em C (Módulo 4)**:\n\n"
            "- **Todo algoritmo recursivo em C exige 2 partes obrigatórias:**\n"
            "  1. **Caso Base (Condição de Parada):** Ex: `if (n <= 1) return 1;`. Sem ele, a função chama a si mesma infinitamente até esgotar a memória Stack (**Stack Overflow**).\n"
            "  2. **Passo Recursivo:** Reduz o problema em direção ao caso base (ex: `return n * fatorial(n - 1);`).\n\n"
            "- **Rastreamento na Call Stack para `fatorial(4)`:**\n"
            "  - **Empilhamento (Ida):** `fat(4)` espera `4 * fat(3)` → `fat(3)` espera `3 * fat(2)` → `fat(2)` espera `2 * fat(1)` → `fat(1)` atinge o **Caso Base e retorna `1`**.\n"
            "  - **Desempilhamento (Volta):** `fat(2) = 2 * 1 = 2` → `fat(3) = 3 * 2 = 6` → `fat(4) = 4 * 6 = 24`!"
        ),
    ),
    (
        ("bubble", "selection", "insertion", "merge", "quick", "ordenação", "ordenacao", "23, 4, 67"),
        "Comparativo e Passo a Passo dos Métodos de Ordenação em C (Aulas 5 e 7)",
        (
            "Pelos slides das **Aulas 5 e 7 — Métodos de Ordenação em C (Prof. Luiz Guilherme / MULTIVIX)** usando o vetor oficial `V = [23, 4, 67, -8, 21]`:\n\n"
            "| Algoritmo | Melhor Caso | Pior Caso | Estável? | Como funciona no vetor `[23, 4, 67, -8, 21]` |\n"
            "| :--- | :---: | :---: | :---: | :--- |\n"
            "| **Bubble Sort** | $O(N)$ | $O(N^2)$ | **Sim** | Compara pares vizinhos `V[i]` e `V[i+1]`. Na 1ª passada com `do-while(continua != 0)`, o `67` borbulha até o fim (`[4, 23, -8, 21, 67]`). |\n"
            "| **Selection Sort** | $O(N^2)$ | $O(N^2)$ | **Não** | Procura o índice `menor` no restante do array e faz **1 única troca por rodada** (`i=0` acha `-8` e troca com `23` → `[-8, 4, 67, 23, 21]`). |\n"
            "| **Insertion Sort** | $O(N)$ | $O(N^2)$ | **Sim** | Analogia das **cartas de baralho**: guarda `aux = V[i]` e desloca os maiores uma casa à frente (`V[j] = V[j-1]`) antes de inserir `aux`. |\n"
            "| **Merge Sort** | $O(N \\log N)$ | $O(N \\log N)$ | **Sim** | Divide o array ao meio recursivamente (`mergeSort`) e intercala (`merge`) usando vetor auxiliar `temp = malloc(...)` e `free(temp)`. |\n"
            "| **Quick Sort** | $O(N \\log N)$ | $O(N^2)$ | **Não** | Escolhe um **pivô** e particiona in-place: menores à esquerda do pivô e maiores à direita. |"
        ),
    ),
    (
        ("salto", "/26", "/18", "172.16.40.30", "192.168.0.20", "192.168.0.55", "regra de ouro", "regras de ouro", "broadcast par", "sub-rede ímpar", "sub-rede impar", "subrede", "sub-rede"),
        "Cálculo de Sub-redes: Fórmula do Salto Mágico, Desafios 1 e 2 e As 3 Regras de Ouro (Aula 6)",
        (
            "De acordo com a **Aula 6 — Guia Visual de Sub-redes (Prof. Luiz Guilherme / MULTIVIX, Slides 1 a 24)**:\n\n"
            "1. **Fórmulas Fundamentais (Slides 5 a 11):**\n"
            "   - **Bits de Host ($h$):** $h = 32 - \\text{CIDR}$ (quantidade de bits `0` na máscara).\n"
            "   - **Total de IPs por sub-rede:** $2^h$ · **Hosts Válidos:** $2^h - 2$ (desconta Rede e Broadcast).\n"
            "   - **Fórmula do Salto Mágico:** $\\text{Salto} = 256 - \\text{Octeto Misto da Máscara}$.\n\n"
            "2. **Desafio 1 dos Slides (`192.168.0.20/26` e `192.168.0.55/26` — Slides 12 a 20):**\n"
            "   - Máscara `/26` = `255.255.255.192` → **Salto = $256 - 192 = 64$**.\n"
            "   - As 4 sub-redes começam nos múltiplos pares de 64: **`.0`**, **`.64`**, **`.128`** e **`.192`**.\n"
            "   - A 1ª sub-rede vai de `192.168.0.0` (Rede) até `192.168.0.63` (Broadcast), com hosts válidos de **`.1` a `.62`**. Como **`.20` e `.55` estão entre `.1` e `.62`**, pertencem à **mesma sub-rede** e conversam direto via **Switch**!\n\n"
            "3. **Desafio 2 dos Slides (`172.16.40.30` com `255.255.192.0` — Slide 21):**\n"
            "   - A variação ocorre no **3º octeto** (`192`). Salto = $256 - 192 = 64$ no 3º octeto (`172.16.0.0`, `172.16.64.0`, `172.16.128.0`...).\n"
            "   - Como `40` está entre `0` e `63`, a rede é **`172.16.0.0`**, a próxima rede é `172.16.64.0`, e o **Broadcast é `172.16.63.255`**!\n\n"
            "4. **As 3 Regras de Ouro do Roteamento (Slide 23):**\n"
            "   - **Regra 1 (Não existe Sub-rede Ímpar):** O endereço de Rede é **SEMPRE PAR** (`.0`, `.64`, `.128`, `.192`).\n"
            "   - **Regra 2 (Não existe Broadcast Par):** O endereço de Broadcast é **SEMPRE ÍMPAR** (`.63`, `.127`, `.191`, `.255`).\n"
            "   - **Regra 3 (Os 2 Intocáveis):** Jamais atribua o endereço de Rede ou o de Broadcast a um computador ou roteador."
        ),
    ),
    (
        ("/23", "/24", "super-rede", "superrede", "510", "255.255.254.0", "cidr", "gateway", "8.8.8.8", "classes", "privado", "multihomed"),
        "Endereçamento IPv4, Gateway Padrão (`8.8.8.8`), Classes A–E e Super-rede `/23` (Aula 5)",
        (
            "De acordo com a **Aula 5 — Endereçamento IP e Roteamento (Prof. Luiz Guilherme / MULTIVIX, Slides 1 a 41)**:\n\n"
            "1. **Anatomia do IPv4 e Máscara como Filtro (Slides 2 a 12):**\n"
            "   - Todo IPv4 tem **32 bits** divididos em **4 octetos de 8 bits** (`0` a `255`), totalizando $2^{32} \\approx 4,29$ bilhões de endereços.\n"
            "   - Na máscara de sub-rede, **bits `1` (`255`) travam a Rede (Network ID)** e **bits `0` (`0`) liberam os Hosts (Host ID)**.\n\n"
            "2. **Gateway Padrão e Roteadores (Slides 13 a 19):**\n"
            "   - Quando seu PC (`192.168.1.10/24`) quer acessar `8.8.8.8` (DNS do Google), ele compara os 3 primeiros octetos (`192.168.1` $\\neq$ `8.8.8`), percebe que o destino está **fora da rede local** e entrega o pacote ao **Gateway Padrão (Roteador)**.\n\n"
            "3. **Comparativo `/24` vs Super-rede CIDR `/23` (Slides 37 a 40):**\n"
            "   - **Padrão `/24` (`255.255.255.0`):** Tem $8$ bits zeros $\\rightarrow 2^8 - 2 =$ **254 hosts** (`192.168.0.1` a `192.168.0.254`).\n"
            "   - **Super-rede `/23` (`255.255.254.0`):** Devolve 1 bit da máscara para os hosts ($9$ bits zeros) $\\rightarrow 2^9 - 2 =$ **510 hosts**, fundindo as faixas `192.168.0.0` até `192.168.1.255` em uma única rede!"
        ),
    ),
]


def _extrair_secao_relevante(
    mensagem: str,
    conteudo_modulo: str,
    resultados: list[ResultadoBusca],
) -> tuple[str, str, str, str]:
    """
    Responde de forma inteligente à pergunta do aluno combinando síntese especializada
    e a seção mais relevante dos slides (nunca devolvendo apenas um título vazio).
    Retorna: (titulo_secao, explicacao_rica, codigo_extraido, fonte_principal)
    """
    msg_lower = mensagem.lower().strip()

    # 1. Reúne todas as seções ricas do módulo atual + documentos encontrados na Biblioteca
    secoes: list[dict[str, str]] = []
    if conteudo_modulo.strip():
        secoes.extend(_dividir_em_secoes_ricas(conteudo_modulo, "Módulo Atual dos Slides"))
    for r in resultados:
        if r.documento.conteudo.strip():
            secoes.extend(_dividir_em_secoes_ricas(r.documento.conteudo, r.documento.titulo))

    palavras_pergunta = [
        p
        for p in re.findall(r"[0-9A-Za-zÀ-ÖØ-öø-ÿ_/]+", msg_lower)
        if len(p) >= 2
        and p
        not in {
            "com",
            "uma",
            "para",
            "por",
            "que",
            "como",
            "qual",
            "quais",
            "sobre",
            "professor",
            "pouco",
            "duvida",
            "dúvida",
            "explica",
            "explique",
            "mostre",
            "exemplo",
            "passo",
            "facil",
            "fácil",
            "este",
            "esta",
            "isso",
            "disso",
        }
    ]

    melhor_secao: Optional[dict[str, str]] = secoes[0] if secoes else None
    melhor_score = -1

    for sec in secoes:
        titulo_l = sec["titulo"].lower()
        corpo_l = sec["corpo"].lower()
        score = 0
        for p in palavras_pergunta:
            if p in titulo_l:
                score += 6
            if p in corpo_l:
                score += 2
        if score > melhor_score:
            melhor_score = score
            melhor_secao = sec

    # 2. Verifica se a pergunta bate com um tópico especializado para resposta ainda mais didática
    for gatilhos, titulo_esp, resposta_esp in _RESPOSTAS_ESPECIALIZADAS:
        if any(g in msg_lower for g in gatilhos):
            cod = melhor_secao["codigo"] if melhor_secao else ""
            fonte_esp = melhor_secao["fonte"] if melhor_secao else "Slides Prof. Luiz Guilherme (MULTIVIX)"
            complemento = ""
            if melhor_secao and melhor_score >= 6:
                linhas_sec = [
                    ln.strip()
                    for ln in melhor_secao["corpo"].splitlines()
                    if ln.strip() and not ln.strip().startswith("#")
                ][:6]
                if linhas_sec:
                    complemento = (
                        f"\n\n**Trecho adicional dos slides ({melhor_secao['titulo']}):**\n"
                        + "\n".join(linhas_sec)
                    )
            return (titulo_esp, resposta_esp + complemento, cod, fonte_esp)

    # 3. Se o aluno pediu questão de prova / quiz no chat
    if any(k in msg_lower for k in ("questão de prova", "questao de prova", "quiz", "me faça uma questão")):
        if melhor_secao:
            linhas_corpo = [ln for ln in melhor_secao["corpo"].splitlines() if ln.strip()][:10]
            explicacao_q = (
                "Preparei os pontos essenciais de prova sobre **"
                + melhor_secao["titulo"]
                + "**:\n\n"
                + "\n".join(linhas_corpo)
                + "\n\n💡 **Dica prática:** Clique no botão roxo **\"Simulado 20 Questões (A–E)\"** na barra superior (ou na aba da lousa) para responder às 20 questões comentadas deste conteúdo!"
            )
            return (
                f"Revisão para Prova — {melhor_secao['titulo']}",
                explicacao_q,
                melhor_secao["codigo"],
                melhor_secao["fonte"],
            )

    # 4. Resposta construída a partir da melhor seção completa encontrada nos slides
    if melhor_secao:
        linhas_corpo = [
            ln
            for ln in melhor_secao["corpo"].splitlines()
            if ln.strip()
        ]
        # Garante até 14 linhas ricas (incluindo tabelas e listas) sem cortar no meio
        corpo_formatado = "\n".join(linhas_corpo[:14]).strip()
        return (
            melhor_secao["titulo"],
            corpo_formatado,
            melhor_secao["codigo"],
            melhor_secao["fonte"],
        )

    return ("Conceito do Módulo", "Selecione um módulo ou digite o tema específico da sua dúvida.", "", "")


def montar_resposta_offline_biblioteca(
    mensagem: str,
    materia: "Materia",
    modulo: Optional["ModuloMateria"],
    resultados: list[ResultadoBusca],
    motivo: str = "",
    conteudo_modulo: str = "",
) -> RespostaProfessor:
    """Responde diretamente à dúvida do aluno com explicação completa, didática e citada."""
    fontes = converter_resultados_em_fontes(resultados)
    titulo = f"{modulo.ordem}. {modulo.titulo}" if modulo else materia.nome

    titulo_sec, explicacao_direta, codigo_sec, fonte_principal = _extrair_secao_relevante(
        mensagem=mensagem,
        conteudo_modulo=conteudo_modulo,
        resultados=resultados,
    )

    nomes_fontes = [r.documento.titulo for r in resultados[:2]]
    citacao_str = (
        f"Slides Prof. Luiz Guilherme G. F. Spolador (MULTIVIX) — {fonte_principal}"
        + (f" ({'; '.join(nomes_fontes)})" if nomes_fontes else "")
    )

    trecho_cod_chat = ""
    if codigo_sec and any(
        termo in mensagem.lower()
        for termo in ("código", "codigo", "implement", "função", "funcao", "swap", "malloc", "calloc", "sort", "ponteiro", "c ")
    ):
        lang = modulo.linguagem_codigo if modulo else ("c" if materia.id == "estruturas_de_dados_1" else "python")
        linhas_c = codigo_sec.splitlines()[:16]
        trecho_cod_chat = f"\n\n```{lang}\n" + "\n".join(linhas_c) + "\n```"

    fala = (
        f"### {titulo_sec}\n\n"
        f"{explicacao_direta}"
        f"{trecho_cod_chat}\n\n"
        f"---\n"
        f"📚 **Fonte citada:** {citacao_str}."
    )

    # Mantém o markdown completo do módulo na lousa para não destruir a paginação de slides!
    markdown_lousa = conteudo_modulo.strip()
    if not markdown_lousa and resultados:
        markdown_lousa = resultados[0].documento.conteudo.strip()
    if not markdown_lousa:
        markdown_lousa = explicacao_direta

    quiz_obj: Optional[QuizLousa] = None
    if modulo and modulo.quiz_inicial:
        quiz_obj = QuizLousa(
            pergunta=modulo.quiz_inicial.pergunta,
            alternativas=modulo.quiz_inicial.alternativas,
            correta_indice=modulo.quiz_inicial.correta_indice,
            explicacao=modulo.quiz_inicial.explicacao,
        )

    return RespostaProfessor(
        fala=fala,
        expressao="explicando",
        lousa=LousaConteudo(
            titulo=titulo,
            subtitulo=f"{materia.nome} · Fonte: Prof. Luiz Guilherme (MULTIVIX)",
            markdown=markdown_lousa,
            codigo= (modulo.exemplo_codigo if modulo and modulo.exemplo_codigo else codigo_sec),
            linguagem_codigo=modulo.linguagem_codigo if modulo else "c",
            diagrama_mermaid=_sanitizar_mermaid(modulo.diagrama_padrao if modulo else ""),
            quiz=quiz_obj,
        ),
        fontes=fontes,
        sugestoes_proximos_passos=obter_sugestoes_contextuais(materia, modulo),
        provedor_usado="tutor_ancorado",
        modelo_usado="slides_multivix",
        tarefa_classificada="didatica",
        observacao_sistema="",
    )
