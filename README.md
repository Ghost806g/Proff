# 🎓 ProjetoProfessor — Plataforma Acadêmica Interativa & Sala de Aula Dinâmica

> **Descrição curta para o GitHub ("About"):**  
> Plataforma acadêmica interativa com tutor de IA híbrido (Prof. Atlas / Toca-Fitas: Ollama + Gemini/OpenAI/Claude), 20 apresentações reais no Google Slides (142 slides 16:9 HD), compilador interativo de código C (GCC), C# (.NET) e Python, Simulado Oficial de 60 questões comentadas (Modo Treino e Modo Prova Cronometrada com histórico SQLite) e exportador de apostilas em PDF/Markdown.

---

## ✨ Visão Geral do Projeto

O **ProjetoProfessor** transforma o estudo universitário de **Ciência da Computação / Sistemas de Informação** em uma **Sala de Aula Dinâmica** completa, rodando localmente no navegador (`http://localhost:5173` + API FastAPI em `http://127.0.0.1:8000`) ou como **Aplicativo Desktop Nativo** (via lançador em 1 clique e wrapper **Tauri v2**).

### Principais Funcionalidades

1. **📊 Palco de Slides Profissionais 16:9 (Google Slides + PyMuPDF HD)**:
   - **20 apresentações reais** geradas via API oficial do Google Slides no padrão visual acadêmico (barra vertical `#C0161D`, títulos em destaque, caixas de código com syntax highlighting, tabelas comparativas e notas do apresentador) e renderizadas em **142 lâminas PNG HD (16:9)** para navegação instantânea offline com setas do teclado (`←` / `→`) e modo tela cheia.
   - Permite abrir cada apresentação diretamente no **Google Slides**, baixar o **PDF original** ou importar novos PDFs de aula em tempo real.

2. **💻 Laboratório Interativo de Código (`GCC`, `.NET SDK` e `Python`)**:
   - Editor de código integrado na lousa e nos cartões do Simulado com botão **"▶ Compilar e Executar"**.
   - Compila e executa **Linguagem C** nativamente via `gcc` (MinGW-w64), **C#** via `dotnet run` (.NET SDK com projeto pré-aquecido) e **Python 3** para simuladores de redes, exibindo saída real (`stdout` / `stderr`), código de retorno e tempo de execução em milissegundos, além de suporte a entrada padrão (`stdin`).

3. **🏆 Simulado Oficial de Prova (60 Questões A–E Autossuficientes)**:
   - **20 questões inéditas de múltipla escolha (`A` a `E`) por disciplina** (`60` no total), 100% autossuficientes, com bloco de código/topologia embutido no enunciado e **Resolução Completa do Professor em 3 partes**:
     1. *Resolução Detalhada do Professor*;
     2. *Código e Rastreamento Passo a Passo*;
     3. *Análise individual de por que as demais alternativas estão incorretas*.
   - **🎯 Modo Treino** (correção e gabarito imediato a cada clique) e **⏱️ Modo Prova Oficial Cronometrada** (cronômetro ao vivo, entrega final com **Boletim Oficial de Nota `0.0` a `10.0`**, diagnóstico de tópicos para revisão e gravação automática no **Histórico de Notas SQLite**).
   - Botão **"💬 Perguntar ao Prof. Atlas sobre esta Questão"** em cada cartão para enviar a questão diretamente ao chat lateral do professor.

4. **🎛️ Motor de IA Híbrido "Toca-Fitas" (`Deck A Local` + `Deck B Nuvem`)**:
   - **Fita Local (Deck A)**: Integração nativa com **Ollama** (`llama3`, `qwen2.5-coder`, `nomic-embed-text`, etc.) para operação 100% offline.
   - **Fita Nuvem (Deck B)**: Troca instantânea de fita entre **Google Gemini**, **OpenRouter**, **OpenAI**, **Groq** e **Anthropic Claude**, com fallback pedagógico local baseado nos slides e apostilas quando offline.

5. **📚 Biblioteca Acadêmica com Busca Híbrida (`SQLite FTS5` + Vetores)**:
   - Sistema de plugins (`materias_local`, `slides_imagens`, `kiwix` para arquivos `.zim` offline, `wikipedia` PT-BR e `github` com repositórios curados) com citação explícita das fontes em todas as respostas do Prof. Atlas.

6. **🖨️ Exportador de Apostilas em PDF A4 & Integração VS Code `Markdown PDF`**:
   - Gera apostilas formatadas para impressão/PDF em 3 modos: **Aula do Módulo Atual**, **Apostila Completa da Disciplina** ou **Caderno de Simulado (com ou sem gabarito)**.
   - Inclui perfil `.vscode/settings.json` + `.vscode/markdown-pdf.css` e botão **"📄 Exportar .MD (VS Code Markdown PDF)"** que grava o arquivo `.md` consolidado em `Exportados_Markdown/` pronto para conversão em 1 clique no VS Code.

---

## 🏛️ Arquitetura das 4 Pastas Obrigatórias

```mermaid
flowchart LR
    subgraph UI["4. VisualDoProfessor (React 19 + TS + Tailwind v4 + Tauri v2)"]
        Palco["Palco de Slides 16:9 HD"]
        LabCodigo["Executor Interativo (C / C# / Python)"]
        SimuladoUI["Simulado 60 Questões (Treino & Prova Cronometrada)"]
        ChatAtlas["Chat Tira-Dúvidas (Prof. Atlas)"]
    end

    subgraph Brain["3. Cerebro (FastAPI + Toca-Fitas + SQLite)"]
        API["FastAPI (Cerebro/api.py)"]
        Roteador["Roteador Pedagógico & Sintetizador"]
        Executor["Executor Nativo (gcc / dotnet / python)"]
        TocaFitas["Toca-Fitas (Ollama Local + Gemini/OpenAI/Claude)"]
        MemoriaDB[("SQLite (sessoes.db)")]
    end

    subgraph Lib["2. Biblioteca (Plugins + Índice FTS5/Vetorial)"]
        GSlides["Motor PyMuPDF + Google Slides (142 PNGs HD)"]
        Plugins["Plugins: Local · Kiwix (.zim) · Wikipédia · GitHub"]
        BibDB[("SQLite FTS5 (biblioteca.db)")]
    end

    subgraph Curriculo["1. Materias (3 Disciplinas · 20 Módulos)"]
        ED1["ED1: Estruturas de Dados 1 (100% em C)"]
        RC1["RC1: Redes de Computadores 1 (TCP/IP & Sub-redes)"]
        MLP3["MLP3: Modelos de Linguagens III (C# e .NET)"]
    end

    UI <-->|"REST JSON + Mídia Estática"| API
    API --> Roteador
    API --> Executor
    API --> MemoriaDB
    Roteador --> TocaFitas
    Roteador --> Plugins
    Plugins --> BibDB
    GSlides --> Curriculo
    Plugins --> Curriculo
```

---

## 📖 Disciplinas, Módulos e Apresentações no Google Slides (20 Decks)

### 1. Estruturas de Dados 1 (`ED1` — 100% em Linguagem C · 7 Módulos)
*Baseado nos slides do Prof. Luiz Guilherme G. F. Spolador (MULTIVIX)*

| # | Módulo (`ID`) | Tópicos Principais em C | Apresentação Google Slides |
| :-: | :--- | :--- | :--- |
| 1 | `m01_ponteiros_memoria` | Operadores `&` e `*`, `**pp_x`, aritmética `ptr++`, structs `->` e `swap_correto` | [Abrir no Google Slides](https://docs.google.com/presentation/d/1uO3bJ6Zc1DlrsYeY5UITSv1pCxeal3wEp8V7tso551c/edit) |
| 2 | `m02_alocacao_dinamica` | Stack vs Heap, `<stdlib.h>`, `sizeof`, `malloc`, `calloc`, `realloc` e `free` | [Abrir no Google Slides](https://docs.google.com/presentation/d/1SJDZ97NjkrHFubrzBhZCV4Dz_oRDZE_nyjtHEEQ1y_8/edit) |
| 3 | `m03_matrizes_estruturadas` | Matrizes `M[i][j]`, diagonais principal/secundária, transposta e Triângulo de Pascal | [Abrir no Google Slides](https://docs.google.com/presentation/d/1ExqgOtMlORKNR7QPsfTfv6q21rC8Q2bMJ_RWBE4TOKQ/edit) |
| 4 | `m04_recursividade_c` | Caso base vs passo recursivo, pilha de chamadas, Fibonacci e Busca Binária $O(\log n)$ | [Abrir no Google Slides](https://docs.google.com/presentation/d/1bEPWKtXtfN6xP_EiclmPoyv4iquC825InRwTo1Xv9Gc/edit) |
| 5 | `m05_ordenacao_basica` | Bubble Sort (com flag `trocou`) e Selection Sort ($O(n^2)$ comparações, $O(n)$ trocas) | [Abrir no Google Slides](https://docs.google.com/presentation/d/1uzlVthCcWpF7mSNdXkg1IlzdGc8LySXxz0_Q3w1ilnk/edit) |
| 6 | `m06_insertion_sort` | Insertion Sort passo a passo, variável `chave`, deslocamento `v[j+1] = v[j]` e estabilidade | [Abrir no Google Slides](https://docs.google.com/presentation/d/13HXEpZm7S1ngzr1OdZXZBgoiW8wxtUeX0Swnx15x1Og/edit) |
| 7 | `m07_merge_quick_sort` | Divisão e Conquista: Merge Sort $\Theta(n \log n)$ e Quick Sort (`particionar`) | [Abrir no Google Slides](https://docs.google.com/presentation/d/16VaMnctP3AaaHD7stZ-N67_NsjqCjIBMt4qQzeMSK04/edit) |

### 2. Redes de Computadores 1 (`RC1` — Arquitetura TCP/IP & Sub-redes · 7 Módulos)
*Baseado nos slides do Prof. Luiz Guilherme G. F. Spolador (MULTIVIX)*

| # | Módulo (`ID`) | Tópicos Principais | Apresentação Google Slides |
| :-: | :--- | :--- | :--- |
| 1 | `m01_introducao_redes` | Comutação de pacotes vs circuitos e 4 componentes do atraso ($d_{\text{trans}} = L/R$, $d_{\text{prop}} = d/s$) | [Abrir no Google Slides](https://docs.google.com/presentation/d/1kVxkqeiZayGrc7PbJxDZx8TwhU7-0nvikIS4T6Gupi8/edit) |
| 2 | `m02_osi_tcpip` | Modelo OSI (7 camadas) vs Pilha TCP/IP e encapsulamento de PDUs | [Abrir no Google Slides](https://docs.google.com/presentation/d/1jGld8NoNnZ_WfcFi1q92FvXJC_uBjYqZ5bM6cP1pyXs/edit) |
| 3 | `m03_camada_aplicacao` | HTTP/HTTPS (métodos e status codes) e resolução hierárquica DNS (UDP/53) | [Abrir no Google Slides](https://docs.google.com/presentation/d/1mx4dLcSAjIBLD5xqiEa_NdtxeqjEAR5asIOWbeyFaFY/edit) |
| 4 | `m04_camada_transporte` | TCP vs UDP, portas, Three-Way Handshake (`SYN`, `SYN-ACK`, `ACK`) e controle de congestionamento | [Abrir no Google Slides](https://docs.google.com/presentation/d/1AFi_7vOulSIsjwbBEQq-fE4B_QRG5jlBPNj4j8F4suY/edit) |
| 5 | `m05_camada_rede_ip` | Endereçamento IPv4 (32 bits), Máscara, Gateway Padrão (`8.8.8.8`), Classes A–E e Super-rede CIDR `/23` (510 hosts) | [Abrir no Google Slides](https://docs.google.com/presentation/d/164sP4ZBE4LUJWOY5L1gpDB8SGzOuOose9RP_Bnh2Ej4/edit) |
| 6 | `m06_subredes_guia` | Guia Visual de Sub-redes: Fórmula $2^h - 2$, Tabela `/24` a `/30`, Salto Mágico ($256 - M$), Classe B `/18` e As 3 Regras de Ouro | [Abrir no Google Slides](https://docs.google.com/presentation/d/1D5pgN-YMKNfKJJ45DCPtXpjPSrmhpVxjjzwGvbaiAFM/edit) |
| 7 | `m07_camada_enlace` | Endereçamento MAC (48 bits), protocolo ARP e autoaprendizado de Switches L2 | [Abrir no Google Slides](https://docs.google.com/presentation/d/1KuaXG2Z5wSOsEw61XctGuFrwje4-zF4m1QfZieXJkvU/edit) |

### 3. Modelos de Linguagens de Programação III (`MLP3` — C# e .NET · 6 Módulos)
*Baseado no material do Prof. Antonio Izo Júnior*

| # | Módulo (`ID`) | Tópicos Principais em C# (.NET) | Apresentação Google Slides |
| :-: | :--- | :--- | :--- |
| 1 | `m01_fundamentos_csharp_dotnet` | Plataforma .NET, CLI `dotnet` (`--version`, `new console`, `run`), variáveis (`string`, `int`, `double`, `bool`) e `camelCase` | [Abrir no Google Slides](https://docs.google.com/presentation/d/1tftWaPaaj2_yCUP9dVEUTQH_NCViDYlVmlYN-ZApaZk/edit) |
| 2 | `m02_entrada_saida_decisoes` | `Console.ReadLine()`, coalescência nula `??`, interpolação `$"..."`, `{media:F1}`, `if/else`, ternário `? :` e laço `for` | [Abrir no Google Slides](https://docs.google.com/presentation/d/1M5AenxgxBRXsymJaJJb5cWpGlqYQ7LGgT3qV9Z1CgAs/edit) |
| 3 | `m03_colecoes_list_loops` | Coleções `List<T>` (`Add`, `Count`, `RemoveAt`), índices base zero (`0..Count-1`), `foreach` vs `for` e menu `while` | [Abrir no Google Slides](https://docs.google.com/presentation/d/1ij3ud8kdLxgYdt1haufm1cjltKlb6n1RfzKiUZKpL-s/edit) |
| 4 | `m04_validacao_excecoes_depuracao` | Validação segura com `int.TryParse(texto, out int n)`, `try / catch (FormatException)` e Depuração (*Breakpoint*, *Step Over*) | [Abrir no Google Slides](https://docs.google.com/presentation/d/1tqF5SQOSuQonvN4Zgmo_VF4gag9HNgEB2UhUrfEnWI4/edit) |
| 5 | `m05_metodos_parametros_retorno` | Modularização com métodos (`1 tarefa por método`), Definir vs Chamar, Parâmetro vs Argumento, `void` vs `return` e escopo local | [Abrir no Google Slides](https://docs.google.com/presentation/d/19esyD2B2TS3OsX22zIBsKZHNOfING61jQmA9cWDnSnA/edit) |
| 6 | `m06_projeto_tarefas_poo` | Projeto Lista de Tarefas Modularizada (`Main` enxuto) e introdução a Classes e Objetos (`class Pessoa`, `{ get; set; }`, `Apresentar()`) | [Abrir no Google Slides](https://docs.google.com/presentation/d/1RmYKW9AwI5hNww5ZILzS7GvBk-MghrtF_5czGpyrU5I/edit) |

---

## 🚀 Como Executar o Projeto

### Opção 1: Lançador Desktop em 1 Clique (Windows)
Basta dar dois cliques em:
```bat
Iniciar_ProjetoProfessor_Desktop.bat
```
Ele sobe automaticamente o backend FastAPI (`127.0.0.1:8000`) e o frontend Vite (`127.0.0.1:5173`) em segundo plano e abre o **ProjetoProfessor** em uma janela dedicada de aplicativo desktop (`1440x900`).

### Opção 2: Script PowerShell de Desenvolvimento
```powershell
.\iniciar_beta.ps1
```
- **Interface da Sala de Aula**: `http://localhost:5173`
- **Documentação Swagger da API**: `http://127.0.0.1:8000/docs`

### Opção 3: Inicialização Manual (Backend + Frontend)
```powershell
# Terminal 1 — Backend FastAPI (Python 3.11+)
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m uvicorn Cerebro.api:app --host 127.0.0.1 --port 8000 --reload

# Terminal 2 — Frontend React + Vite
cd VisualDoProfessor
npm install
npm run dev
```
