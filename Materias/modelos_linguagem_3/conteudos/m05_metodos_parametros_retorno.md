# Módulo 5 — Métodos na Prática: Responsabilidade Única, Parâmetros, Argumentos, `void` vs `return` e Escopo

*(Baseado nos slides da Aula 03 de Programação C# e .NET — Prof. Antonio Izo Júnior)*

## 1. Menos Repetição, Mais Intenção: 1 Tarefa por Método (Slides 1 a 4)

Quando o menu, a validação de entrada e todas as operações (adicionar, listar, remover) crescem misturadas dentro do mesmo bloco `while`, fica difícil localizar um erro ou alterar uma parte do sistema.

- **O que é um Método?** É um **bloco de código com nome**, criado para executar **uma ação que faz sentido por si só**.
- **Regra de Design (Slide 4)**: **1 tarefa por método** (*Responsabilidade Única*).

```csharp
static void MostrarBoasVindas()
{
    Console.WriteLine("Olá, turma!");
}
```

---

## 2. Escrever o Método Não é o Mesmo que Executá-lo! (Slide 5)

Em C#, trabalhar com métodos envolve dois momentos distintos:

| Momento | Exemplo em C# | O que acontece no programa |
| :--- | :--- | :--- |
| **1. Definição (Declaração)** | `static void MostrarBoasVindas() { Console.WriteLine("Olá!"); }` | Apenas **ensina ao programa** como realizar a ação. Sozinha, a definição não exibe nada na tela. |
| **2. Chamada (Invocação)** | `MostrarBoasVindas();` | **Pede para executar** o método! Os parênteses `()` e o ponto e vírgula `;` são obrigatórios na chamada. |

> **Experimente (Slide 5):** Se chamarmos `MostrarBoasVindas();` duas vezes seguidas no programa principal, a mensagem `"Olá!"` será impressa **duas vezes** no console, sem precisarmos duplicar o `Console.WriteLine`!

---

## 3. Parâmetros vs Argumentos: Variando a Ação sem Duplicar o Método (Slide 6)

Para que um método funcione com dados diferentes a cada chamada, declaramos **parâmetros** entre os parênteses:

```csharp
// 'string nome' é o PARÂMETRO (a variável de entrada na definição)
static void Saudar(string nome)
{
    Console.WriteLine($"Olá, {nome}!");
}

// "Ana" e "Ravi" são os ARGUMENTOS (os valores reais enviados em cada chamada)
Saudar("Ana");  // Resultado: Olá, Ana!
Saudar("Ravi"); // Resultado: Olá, Ravi!
```

- **Definição Oficial de Prova (Slides 6 e 14 — Bilhete de Saída)**:
  - **Parâmetro**: é a **variável de entrada** declarada na assinatura do método (`string nome`).
  - **Argumento**: é o **valor real enviado** no momento da chamada do método (`"Ana"`).

---

## 4. Valor de Retorno (`return`) e Como Escolher entre `void` e `tipo + return` (Slides 7 e 8)

Quando um método calcula, valida ou produz um resultado, ele pode **devolver esse valor** para quem o chamou usando a palavra-chave **`return`**:

```csharp
static int Somar(int a, int b)
{
    return a + b;
}

int total = Somar(7, 5);
Console.WriteLine(total); // Exibe: 12
```

### Pergunta-Guia do Slide 8: *"Quem chamou precisa receber um resultado?"*

| Formato do Método | Quando Usar | Exemplo Oficial (Slide 8) |
| :--- | :--- | :--- |
| **`void` (Ação · Sem Resposta)** | O método apenas executa uma ação direta (mostrar menu, imprimir lista, exibir aviso) e quem chamou **não precisa** receber um valor de volta. | `static void MostrarMenu()` |
| **`tipo + return` (Cálculo · Com Resposta)** | O método calcula um total, valida uma regra ou produz um dado, e quem chamou **precisa receber** esse resultado. O tipo antes do nome (`int`, `double`, `bool`, `string`) deve combinar com o valor do `return`. | `static int Somar(int a, int b)` |

---

## 5. Escopo e Responsabilidade: Variáveis Locais (Slide 9)

```csharp
static void ExibirQuantidade()
{
    int quantidade = 3;
    Console.WriteLine(quantidade);
}

// ERRO se tentar usar 'quantidade' aqui fora:
// 'quantidade' NÃO existe fora de ExibirQuantidade()!
```

- **Regra de Escopo Local (Slide 9)**: variáveis locais pertencem **exclusivamente ao método (ou bloco `{ }`) onde foram criadas**. Quando o método termina, suas variáveis locais deixam de existir.
- **3 Princípios de Organização com Métodos**:
  1. Deixe cada método cuidar de uma **responsabilidade pequena**;
  2. Envie o que ele precisa receber explicitamente por **parâmetros**;
  3. Devolva o resultado com **`return`** quando fizer sentido, evitando depender de variáveis escondidas.

