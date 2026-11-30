# Módulo 4 — Validação com `int.TryParse`, Exceções (`try / catch`) e Depuração (*Breakpoints*)

*(Baseado nos slides da Aula 02 de Programação C# e .NET — Prof. Antonio Izo Júnior)*

## 1. Tratando Entradas Inválidas com `int.TryParse` (Slide 7)

Em um programa real, o usuário nem sempre digita o que esperamos: se o menu pede um número de `1` a `4` e a pessoa digita `"abc"` ou aperta `Enter` em branco, usar `int.Parse(texto)` diretamente **derruba o programa** com um erro fatal (`FormatException`).

A solução profissional em C# para **validar antes de usar** é o método **`int.TryParse`**:

```csharp
string? texto = Console.ReadLine();

if (int.TryParse(texto, out int numero))
{
    Console.WriteLine($"Você digitou {numero}");
}
else
{
    Console.WriteLine("Digite um número válido.");
}
```

### Como o `int.TryParse(texto, out int numero)` Funciona Passo a Passo:
1. Ele **tenta converter** a `string? texto` em um número inteiro **sem lançar exceção**.
2. **Se a conversão der certo (ex.: usuário digitou `"12"`)**:
   - Retorna **`true`** (entra no bloco `if`);
   - Guarda o inteiro convertido (`12`) dentro da variável de saída **`out int numero`**.
3. **Se a conversão falhar (ex.: usuário digitou `"abc"` ou `""`)**:
   - Retorna **`false`** (entra no bloco `else`);
   - Define `numero = 0` e permite exibir uma mensagem amigável sem travar o programa!

---

## 2. Exceções e Tratamento com `try / catch` (Slide 8)

Quando uma operação pode disparar uma falha inesperada em tempo de execução (como converter um formato inválido com `int.Parse`, falha ao abrir um arquivo ou perda de conexão de rede), usamos o bloco **`try / catch`**:

```csharp
try
{
    int valor = int.Parse(texto!);
    Console.WriteLine(valor);
}
catch (FormatException)
{
    Console.WriteLine("O texto não era um número.");
}
```

| Bloco | Responsabilidade |
| :--- | :--- |
| **`try { ... }`** | Executa o trecho de código monitorado que pode falhar (lançar uma exceção). |
| **`catch (FormatException)`** | Captura o tipo específico de erro caso ele ocorra dentro do `try` e executa uma resposta controlada, impedindo que o programa feche abruptamente. |

> **Regra Prática de Ouro (Slide 8 — Prof. Antonio Izo Júnior):**
> - Use **`TryParse`** para **entrada esperada do usuário** (opções de menu, idades, quantidades digitadas no console).
> - Use **`try / catch`** para **exceções inesperadas** que precisam de uma resposta controlada.

---

## 3. Depuração (*Debugging*) — Encontrando a Causa de um Bug (Slide 9)

**Depurar é observar o programa por dentro enquanto ele roda**, em vez de tentar adivinhar onde está o erro. O fluxo de depuração no Visual Studio / VS Code divide-se em **3 passos**:

| Etapa da Depuração | Como executar e para que serve |
| :--- | :--- |
| **01. Breakpoint (Ponto de Parada)** | Clique na margem à esquerda de uma linha de código (bolinha vermelha) para **pausar a execução exatamente ali**. |
| **02. Step Over (Passo a Passo)** | Avance **uma linha por vez** (`F10`) e acompanhe para qual caminho o `if`, o `while` ou o método está indo. |
| **03. Inspecione Variáveis** |Passe o mouse sobre as variáveis (ou olhe o painel *Locals/Watch*) e confira os valores reais de `opcao`, `tarefas.Count` e a condição do `while`. |

- **Pergunta-Chave da Depuração (Slide 9)**:
  > *"Qual valor eu esperava nesta linha — e qual valor existe de verdade?"*

---

## 4. Rodada de Testes com Entradas Ruins (Slide 13)

Um bom programa não é testado apenas quando o usuário acerta tudo (*caminho feliz*); ele também deve sobreviver a **entradas ruins**:

1. **Escolha inválida no menu**: digitar `"abc"` ou `9` no menu $\rightarrow$ `TryParse` captura e pede nova opção.
2. **Listar ou Remover quando a lista está vazia (`Count == 0`)** $\rightarrow$ exibe `"Não há tarefas cadastradas"` e não tenta acessar índice inexistente.
3. **Remover índice `0`, negativo ou maior que `tarefas.Count`** $\rightarrow$ valida `numero >= 1 && numero <= tarefas.Count` antes de chamar `RemoveAt(numero - 1)`.
4. **Sair com a opção `4`** $\rightarrow$ a condição `while (opcao != 4)` torna-se falsa e o laço encerra limpa e imediatamente.

