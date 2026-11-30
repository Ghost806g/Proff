# Módulo 1 — Plataforma .NET, CLI `dotnet`, Variáveis, Tipos e `camelCase` em C#

*(Baseado no Tutorial Aula 1 de Modelos de Linguagens de Programação III — Prof. Antonio Izo Júnior)*

## 1. O que é o C# e o que é a Plataforma .NET? (Página 2)

Para quem está começando do zero ou migrando de outras linguagens, a primeira distinção fundamental é separar **a linguagem** da **plataforma**:

- **C# (*C-Sharp*)**: é a **linguagem de programação** moderna, fortemente tipada e orientada a objetos na qual escrevemos as instruções do nosso programa (aplicações de console, sistemas web, APIs, jogos na Unity, serviços em nuvem e desktop).
- **.NET**: é a **plataforma completa (SDK + Runtime CLR + Bibliotecas Base)** que permite desenvolver, compilar e executar os programas escritos em C#.
  - **Analogia do Prof. Antonio Izo Júnior**: pense no **C#** como o idioma em que você escreve a receita, e no **.NET** como a cozinha equipada com todas as ferramentas que constroem e executam o prato.

---

## 2. Comandos Essenciais do SDK `.NET` no Terminal (Página 2)

Para desenvolver localmente no Visual Studio, VS Code ou terminal, utilizamos a ferramenta de linha de comando (**CLI**) `dotnet`:

| Comando no Terminal | O que ele faz na prática |
| :--- | :--- |
| `dotnet --version` | Verifica se o SDK do .NET está instalado e exibe o número da versão ativa. |
| `dotnet new console -n MeuPrimeiroApp` | Cria uma nova pasta `MeuPrimeiroApp` com um projeto de aplicação de console C# (`.csproj` + `Program.cs`). |
| `dotnet run --project MeuPrimeiroApp` | Compila o código-fonte C# e executa o programa imediatamente no terminal. |

### Nosso Primeiro Programa em `Program.cs` (Figura 1)

Nas versões atuais do .NET (*Top-Level Statements*), um programa de console pode começar diretamente com a instrução `Console.WriteLine`, sem burocracia:

```csharp
// 01 — Primeiro programa em Program.cs
Console.WriteLine("Olá, mundo!");
```

- **`Console.WriteLine(...)`**: exibe o texto entre aspas duplas na tela do terminal e **pula para a linha seguinte** automaticamente.
- **`Console.Write(...)`**: exibe o texto na tela, mas **mantém o cursor na mesma linha** (muito usado antes de pedir que o usuário digite algo).

---

## 3. Variáveis, Tipos de Dados Fundamentais e `camelCase` (Página 3)

Uma **variável** guarda um valor na memória que o programa pode consultar ou alterar. Em C#, toda variável possui um **tipo** bem definido e um **nome**:

| Tipo em C# | Espécie de Valor Armazenado | Exemplo Oficial da Aula 1 (Figura 2) |
| :--- | :--- | :--- |
| `string` | Texto (sequência de caracteres entre aspas duplas `""`) | `string nome = "Ana";` |
| `int` | Números inteiros (positivos, negativos ou zero, sem casas decimais) | `int idade = 20;` |
| `double` | Números reais com casas decimais (ponto no código-fonte: `1.68`) | `double altura = 1.68;` |
| `bool` | Valor lógico booleano: apenas `true` (verdadeiro) ou `false` (falso) | `bool gostaDeCSharp = true;` |

```csharp
// 02 — Variáveis e tipos (Figura 2 — Prof. Antonio Izo Júnior)
string nome = "Ana";
int idade = 20;
double altura = 1.68;
bool gostaDeCSharp = true;
```

### Boas Práticas de Nomenclatura: Convenção `camelCase`
- **Nomes claros revelam intenção**: prefira nomes descritivos como `quantidade`, `nomeDoCliente` ou `totalCompra` em vez de `x`, `n` ou `dado`.
- **Padrão `camelCase` para variáveis locais e parâmetros**: a **primeira palavra começa com letra minúscula** e cada palavra seguinte começa com **letra maiúscula** (`nomeDoCliente`, `gostaDeCSharp`, `notaFinal`).
- **Padrão `PascalCase` para Classes e Métodos em C#**: todas as palavras começam com letra maiúscula (`Console.WriteLine`, `MostrarBoasVindas`, `ListarTarefas`, `Pessoa`).

---

## 4. Os 5 Erros Comuns de Compilação e Como Investigar (Página 6)

Quando o compilador do C# encontra um problema, ele aponta o **arquivo** e o **número da linha**. Os 5 erros mais frequentes em provas e laboratórios são:

1. **Erro de Escrita (*Case-Sensitivity*)**: C# diferencia letras maiúsculas e minúsculas! `Console.WriteLine` funciona, mas `console.writeline` gera erro de compilação.
2. **Falta de Ponto e Vírgula (`;`)**: toda instrução simples em C# deve terminar com `;`.
3. **Chaves Desbalanceadas (`{ }`)**: todo bloco aberto com `{` (em `if`, `for`, `while`, métodos ou classes) precisa ter sua chave de fechamento `}` correspondente.
4. **Ler a Primeira Mensagem de Erro**: um erro na linha 5 pode confundir o compilador nas linhas seguintes. Sempre corrija o **primeiro erro** listado no terminal e rode novamente.
5. **Mudança sem Efeito**: lembre-se de **salvar o arquivo (`Ctrl + S`)** antes de executar `dotnet run`!

