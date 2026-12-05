# 🎓 ProjetoProfessor — Plataforma Acadêmica Interativa & Sala de Aula Dinâmica

> **Descrição curta para o GitHub ("About"):**  
> Plataforma acadêmica interativa com tutor de IA híbrido (Prof. Atlas / Toca-Fitas: Ollama + Gemini/OpenAI/Claude), 9 plugins de conhecimento (Microsoft Learn, IETF RFCs, Wikibooks C, Stack Overflow, Kiwix, Wikipédia, GitHub), 20 apresentações Google Slides (171 slides 16:9 HD), compilador interativo C (GCC), C# (.NET) e Python, Simulado Oficial de 60 questões comentadas e exportador PDF/Markdown.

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

5. **📚 Biblioteca Acadêmica com 9 Plugins & Busca Híbrida (`SQLite FTS5` + Vetores)**:
   - Plugins ativos: `materias_local`, `slides_imagens` (171 slides HD + cache-busting `?v=`), **`microsoft_learn`** (Documentação oficial C#/.NET PT-BR), **`ietf_rfcs`** (RFC 791, 4632, 1918, 9293, 768, 9110, 1035 e 826), **`wikibooks_c`** (Wikibooks PT-BR & Referência ISO C), **`stackoverflow`** (Stack Exchange API + guias de depuração), `kiwix` (`.zim` offline), `wikipedia` PT-BR e `github` curado.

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
| 1 | `m01_ponteiros_memoria` | Operadores `&` e `*`, `**pp_x`, aritmética `ptr++`, structs `->` e `swap_correto` (9 slides) | [Abrir no Google Slides](https://docs.google.com/presentation/d/1uO3bJ6Zc1DlrsYeY5UITSv1pCxeal3wEp8V7tso551c/edit) |
| 2 | `m02_alocacao_dinamica` | Stack vs Heap, `<stdlib.h>`, `sizeof`, `malloc`, `calloc`, `realloc` e `free` (9 slides) | [Abrir no Google Slides](https://docs.google.com/presentation/d/1ye4nLMvS4swkPNHHccjLqCpf8cqoivN1eH1OTeuk80Q/edit) |
| 3 | `m03_matrizes_estruturadas` | Matrizes `M[i][j]` (Row-Major), Triângulo de Pascal e problemas práticos (9 slides) | [Abrir no Google Slides](https://docs.google.com/presentation/d/1cZLwOpF_Xajvd6GZygjf7KJXaQaHpB55whBPxl7pUo8/edit) |
| 4 | `m04_recursividade_c` | Caso base vs passo recursivo, pilha de chamadas e Busca Binária $O(\log n)$ (8 slides) | [Abrir no Google Slides](https://docs.google.com/presentation/d/1_Nl5fL00BSmAtLO5IxQv8EAn3Lo0ppA4Iqe3UED6WvM/edit) |
| 5 | `m05_ordenacao_basica` | Aula 5: Estabilidade (`5a/5b`), Bubble Sort (`continua`/`fim--`) e Selection Sort (10 slides) | [Abrir no Google Slides](https://docs.google.com/presentation/d/192CetaBH9YYk8aleyfaQEDpJQuplHIoF7pFp84WLprg/edit) |
| 6 | `m06_insertion_sort` | Aula 7 (Pt. 1): Insertion Sort passo a passo, Estável, Online e $O(N)$ vs Quick Sort (8 slides) | [Abrir no Google Slides](https://docs.google.com/presentation/d/1_s4kauX2yNaFh5YjGvapxyLNTyvO0UXfxKIHLpW8lMY/edit) |
| 7 | `m07_merge_quick_sort` | Aulas 7 e 8: Merge Sort ($O(N \log N)$ com `malloc`/`free`) e Quick Sort (`particiona(V, 0, 6)`, `pivo = V[inicio]`, pior caso $O(N^2)$) (9 slides) | [Abrir no Google Slides](https://docs.google.com/presentation/d/1jebDE7bSL5q17lkJl3oDpERHGSpKnfEZR7HeFRp2rXg/edit) |

### 2. Redes de Computadores 1 (`RC1` — Arquitetura TCP/IP & Sub-redes · 7 Módulos)
*Baseado nos slides do Prof. Luiz Guilherme G. F. Spolador (MULTIVIX)*

| # | Módulo (`ID`) | Tópicos Principais | Apresentação Google Slides |
| :-: | :--- | :--- | :--- |
| 1 | `m01_introducao_redes` | Comutação de pacotes vs circuitos e 4 componentes do atraso ($L/R$, $d/s$) (7 slides) | [Abrir no Google Slides](https://docs.google.com/presentation/d/1D00zEHcnCn8fBu2TtUXA5ML1PN15oL7jZe2GpZ89KqM/edit) |
| 2 | `m02_osi_tcpip` | Modelo OSI (7 camadas) vs Pilha TCP/IP e encapsulamento de PDUs (7 slides) | [Abrir no Google Slides](https://docs.google.com/presentation/d/16_oaOgEMQnY1AXKA06pWzrdMeNUgCYmVqKG5OFrR1HQ/edit) |
| 3 | `m03_camada_aplicacao` | HTTP/HTTPS (RFC 9110) e resolução hierárquica DNS (RFC 1035, UDP/53) (7 slides) | [Abrir no Google Slides](https://docs.google.com/presentation/d/1vt8pm5-Bxe_Q9VoOzL7-bzsHdDJ1pWbAbjoIfmcWHfs/edit) |
| 4 | `m04_camada_transporte` | TCP (RFC 9293, 3-Way Handshake) vs UDP (RFC 768) e portas (7 slides) | [Abrir no Google Slides](https://docs.google.com/presentation/d/15tF5NsIG0_pu8wMowru1GiEvBkznpXPm8IXhprelP_8/edit) |
| 5 | `m05_camada_rede_ip` | Endereçamento IPv4 (RFC 791), Máscara, Gateway (`8.8.8.8`), Classes A–E e `/23` (15 slides) | [Abrir no Google Slides](https://docs.google.com/presentation/d/164sP4ZBE4LUJWOY5L1gpDB8SGzOuOose9RP_Bnh2Ej4/edit) |
| 6 | `m06_subredes_guia` | Guia Visual de Sub-redes (RFC 4632): $2^h - 2$, Salto Mágico, `/24`–`/30` e `/18` (9 slides) | [Abrir no Google Slides](https://docs.google.com/presentation/d/1D5pgN-YMKNfKJJ45DCPtXpjPSrmhpVxjjzwGvbaiAFM/edit) |
| 7 | `m07_camada_enlace` | Endereçamento MAC (48 bits), ARP (RFC 826) e Switches L2 vs Roteadores (7 slides) | [Abrir no Google Slides](https://docs.google.com/presentation/d/1X_v7yP9nAmz3VvshRQstwFanCIO-8-waN8YBQm4WUB8/edit) |

### 3. Modelos de Linguagens de Programação III (`MLP3` — C# e .NET · 6 Módulos)
*Baseado no material do Prof. Antonio Izo Júnior*

| # | Módulo (`ID`) | Tópicos Principais em C# (.NET) | Apresentação Google Slides |
| :-: | :--- | :--- | :--- |
| 1 | `m01_fundamentos_csharp_dotnet` | Plataforma .NET/CLR, CLI `dotnet`, variáveis e convenções `camelCase`/`PascalCase` (8 slides) | [Abrir no Google Slides](https://docs.google.com/presentation/d/16qL-1QnGRpyvv1vIZ7Z5LwGmozgqKjQgFUSEVYgIOw0/edit) |
| 2 | `m02_entrada_saida_decisoes` | `Console.ReadLine()`, operador `??`, interpolação `{media:F1}`, `if/else`, `? :` e `for` (8 slides) | [Abrir no Google Slides](https://docs.google.com/presentation/d/1cx7Bwsx4IhlTKcmeSuuZg2kalhZkLESoeNe-bhhxwh8/edit) |
| 3 | `m03_colecoes_list_loops` | Coleções `List<T>`, índices base zero (`RemoveAt(n - 1)`), `foreach`, `for` e `while` (8 slides) | [Abrir no Google Slides](https://docs.google.com/presentation/d/1HjYDoQPkWUB6LgpYt5yGOreRab9m2yTMVgU7ywSixiI/edit) |
| 4 | `m04_validacao_excecoes_depuracao` | Validação com `int.TryParse`, `try / catch (FormatException)` e Depuração F5/F9/F10/F11 (8 slides) | [Abrir no Google Slides](https://docs.google.com/presentation/d/1gjhw8xAIRQgNAv0a_P7eahRBrBHAwmjP93OWZH7cb0A/edit) |
| 5 | `m05_metodos_parametros_retorno` | Modularização (`1 tarefa/método`), Parâmetro vs Argumento, `void` vs `return` e escopo (9 slides) | [Abrir no Google Slides](https://docs.google.com/presentation/d/1QVef4mZWbOOagv6faBuHiUH4QK1PeGf0lvSl3KeQpBE/edit) |
| 6 | `m06_projeto_tarefas_poo` | Projeto Lista de Tarefas Modularizada + Classes e Objetos (`class Pessoa`, `{ get; set; }`) (9 slides) | [Abrir no Google Slides](https://docs.google.com/presentation/d/1b63oiAlq00QJ5-wWnJzs-H1TzZJZhk_0ri1L0YkPZGk/edit) |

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
