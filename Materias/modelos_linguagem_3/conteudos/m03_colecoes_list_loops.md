# Módulo 3 — Coleções Genéricas `List<T>`, Índices Base Zero, `foreach` e Laço `while`

*(Baseado nos slides da Aula 02 de Programação C# e .NET — Prof. Antonio Izo Júnior)*

## 1. Coleções Dinâmicas com `List<T>` (Slides 1 a 3)

Para guardar vários valores do mesmo tipo que podem crescer ou diminuir enquanto o programa roda (como uma lista de frutas, nomes ou tarefas), usamos a coleção genérica **`List<T>`** do namespace `System.Collections.Generic`:

```csharp
using System.Collections.Generic;

List<string> frutas = new();
frutas.Add("maçã");
frutas.Add("pera");

Console.WriteLine(frutas.Count); // Exibe: 2
```

| Elemento da `List<T>` | Papel e Funcionamento |
| :--- | :--- |
| `List<string>` | Cria uma lista dinâmica que aceita elementos do tipo `string` (o tipo entre `< >` define o que ela guarda). |
| `Add(item)` | Acrescenta um novo elemento **ao final** da lista. |
| `Count` | Propriedade que informa **quantos itens existem** na lista neste exato momento. |
| `RemoveAt(indice)` | Remove o elemento localizado na posição `indice` e reorganiza os itens seguintes. |

---

## 2. Os Índices Começam em Zero — Não em Um! (Slides 4 e 12)

Em C#, toda lista ou array indexa seus elementos a partir da posição **`0`**:

```csharp
List<string> cores = new()
{
    "azul", "verde", "roxo"
};

Console.WriteLine(cores[0]); // Exibe "azul" (1º item)
cores[1] = "amarelo";        // Troca "verde" por "amarelo" (2º item)
cores.Add("vermelho");       // Adiciona na posição 3 (4º item)
```

- **Posições dos 3 primeiros itens**: **`0 · 1 · 2`**.
- **Fórmula do Último Índice Válido**: **`Count - 1`**.
  - Se uma lista tem `Count == 3` itens, os índices válidos são `0`, `1` e `2`. Tentar acessar `cores[3]` ou `cores[-1]` lança o erro `ArgumentOutOfRangeException`!
- **Por que usamos `tarefas.RemoveAt(indice - 1)` no Projeto da Lista de Tarefas? (Slide 12)**
  - Porque na tela numeramos as tarefas para o usuário começando em `1` (`1. Estudar`, `2. Treinar`), mas a `List<string>` guarda a tarefa `1` no **índice `0`**, a tarefa `2` no **índice `1`**, e assim por diante!

---

## 3. Percorrendo uma Lista com `foreach` (Slide 5)

O laço **`foreach`** visita cada elemento da coleção, um por vez, do primeiro ao último, sem precisarmos controlar variáveis de índice:

```csharp
foreach (string fruta in frutas)
{
    Console.WriteLine(fruta);
}
```

- **Quando usar `foreach`**: quando você quer **ler ou exibir** todos os itens da lista (`1 → 2 → 3`).
- **Quando NÃO usar `foreach`**: **nunca** use `foreach` para adicionar ou remover itens da própria lista enquanto a percorre (`frutas.Remove(...)` dentro do `foreach` causa erro de execução!).
- **Quando usar `for` com índice `i`**: quando você precisa mostrar o **número da posição** na tela (ex.: `$"{i + 1}. {tarefas[i]}"` no Slide 13 da Aula 03).

---

## 4. Repetição com Condição: O Laço `while` e suas 3 Partes (Slide 6)

Diferente do `for` (que conta voltas fixas), o **`while`** repete um bloco **enquanto uma condição booleana for verdadeira** — ideal para manter um **menu interativo** rodando até que o usuário escolha a opção de sair:

```csharp
Console.WriteLine("Digite 0 para sair");
string? entrada = Console.ReadLine();

while (entrada != "0")
{
    Console.WriteLine("Você digitou: " + entrada);
    entrada = Console.ReadLine(); // Atualização obrigatória!
}
```

### As 3 Partes Obrigatórias do Ciclo `while` (Slide 6):
1. **Condição (`entrada != "0"` ou `opcao != 4`)**: pergunta antes de cada volta: *"Ainda continua?"*
2. **Corpo (`{ ... }`)**: as instruções que se repetem a cada ciclo (mostrar menu, executar ação).
3. **Atualização (`entrada = Console.ReadLine();`)**: o que muda dentro do laço para que um dia a condição se torne falsa.
   - **Alerta de Loop Infinito**: se a variável da condição nunca for atualizada dentro do `while`, o programa fica preso no laço para sempre!

