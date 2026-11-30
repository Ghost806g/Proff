# Módulo 6 — Projeto Guiado Lista de Tarefas Modularizada em C# e Introdução a Classes e Objetos

*(Baseado nas Aulas 01, 02 e 03 de Programação C# e .NET — Prof. Antonio Izo Júnior)*

## 1. Planejando Antes de Codificar: A Lista de Tarefas em 4 Ações (Slides 10 a 12 da Aula 03)

No Projeto Guiado das Aulas 02 e 03, transformamos um programa monolítico em uma arquitetura limpa e modularizada. O laço `while (opcao != 4)` no fluxo principal apenas **repete o menu e escolhe a ação**, enquanto cada método executa o detalhe:

| Método Especialista | Assinatura em C# | Responsabilidade Única |
| :--- | :--- | :--- |
| **01. Mostrar Menu** | `static void MostrarMenu()` | Exibe as opções numeradas (`1 Adicionar`, `2 Listar`, `3 Remover`, `4 Sair`). |
| **02. Adicionar Tarefa** | `static void AdicionarTarefa(List<string> tarefas)` | Lê o texto digitado, valida que não está em branco e faz `tarefas.Add(texto)`. |
| **03. Listar Tarefas** | `static void ListarTarefas(List<string> tarefas)` | Se `tarefas.Count == 0`, exibe aviso e retorna; senão, mostra os itens numerados de `1` a `Count`. |
| **04. Remover / Concluir** | `static void RemoverTarefa(List<string> tarefas)` | Valida com `int.TryParse` se o número escolhido está entre `1` e `tarefas.Count` e remove com `tarefas.RemoveAt(numero - 1)`. |

```csharp
// Fluxo Principal Limpo (Slide 12 da Aula 03)
using System.Collections.Generic;

List<string> tarefas = new();
int opcao = 0;

while (opcao != 4)
{
    MostrarMenu();
    if (!int.TryParse(Console.ReadLine(), out opcao))
    {
        Console.WriteLine("Opção inválida! Digite um número de 1 a 4.");
        continue;
    }

    if (opcao == 1)
        AdicionarTarefa(tarefas);
    else if (opcao == 2)
        ListarTarefas(tarefas);
    else if (opcao == 3)
        RemoverTarefa(tarefas);
}
```

---

## 2. Protegendo Limites com Cláusula de Guarda (`return;` em Método `void`) (Slide 13 da Aula 03)

Observe como o método `ListarTarefas` protege a lista vazia logo nas primeiras linhas:

```csharp
static void ListarTarefas(List<string> tarefas)
{
    if (tarefas.Count == 0)
    {
        Console.WriteLine("Lista vazia");
        return; // Encerra o método imediatamente (Early Return)!
    }

    for (int i = 0; i < tarefas.Count; i++)
    {
        Console.WriteLine($"{i + 1}. {tarefas[i]}");
    }
}
```

- **Por que usar `return;` dentro de um método `void`?**
  - Em um método `void`, o comando `return;` (sem nenhum valor após ele) funciona como uma **cláusula de guarda (*early return*)**: se a lista estiver vazia (`tarefas.Count == 0`), ele imprime `"Lista vazia"` e **sai do método imediatamente**, sem precisar colocar o resto do código dentro de um bloco `else`!
- **Proteção na Remoção / Conclusão (`ConcluirTarefa` — Slides 13 e 14)**:
  - Antes de chamar `tarefas.RemoveAt(numero - 1)`, é obrigatório confirmar que `numero >= 1 && numero <= tarefas.Count`.

---

## 3. Primeira Ideia de Classes e Objetos em C# (Página 5 do Tutorial Aula 1)

Além de organizar ações em métodos, o C# é uma linguagem **Orientada a Objetos**. No Tutorial da Aula 1 (Seção 7, Figura 7), conhecemos os 4 pilares iniciais da modelagem com classes:

```csharp
// 07 — Classes e objetos: um molde simples para representar uma pessoa (Figura 7)
class Pessoa
{
    public string Nome { get; set; } = "";

    public void Apresentar()
    {
        Console.WriteLine($"Olá, sou {Nome}.");
    }
}
```

### Como Instanciar e Usar Objetos da Classe `Pessoa`:
```csharp
Pessoa p1 = new Pessoa();
p1.Nome = "Ana";
p1.Apresentar(); // Exibe: Olá, sou Ana.

Pessoa p2 = new Pessoa { Nome = "Ravi" };
p2.Apresentar(); // Exibe: Olá, sou Ravi.
```

| Conceito de POO em C# | Definição Didática (Prof. Antonio Izo Júnior) | Exemplo no Código |
| :--- | :--- | :--- |
| **Classe (`class`)** | Descreve um tipo de objeto; funciona como um **molde / planta** que define quais dados e ações aquele tipo terá. | `class Pessoa { ... }` |
| **Objeto (Instância)** | É cada indivíduo concreto criado na memória a partir do molde da classe (`new Pessoa()`), possuindo seus próprios dados. | `p1` (Ana) e `p2` (Ravi) |
| **Propriedade (`{ get; set; }`)** | Característica que **guarda informação** dentro do objeto, permitindo ler (`get`) e alterar (`set`) seu valor com segurança. | `public string Nome { get; set; } = "";` |
| **Método da Classe** | Comportamento que **executa uma ação** usando os dados do próprio objeto (`{Nome}`). | `public void Apresentar()` |

