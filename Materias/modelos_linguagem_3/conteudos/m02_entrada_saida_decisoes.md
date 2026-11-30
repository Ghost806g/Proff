# Módulo 2 — Entrada/Saída, Interpolação (`$""`), Operador `??`, `if/else`, Ternário e Calculadora de Média

*(Baseado no Tutorial Aula 1 de Modelos de Linguagens de Programação III — Prof. Antonio Izo Júnior)*

## 1. Entrada de Dados com `Console.ReadLine()`, Operador `??` e Interpolação `$""` (Página 3)

Além de mostrar mensagens com `Console.Write` e `Console.WriteLine`, um programa interativo lê dados digitados pelo usuário no teclado:

```csharp
// 03 — Entrada e saída com coalescência nula e interpolação (Figura 3)
Console.Write("Qual é o seu nome? ");
string nome = Console.ReadLine() ?? "visitante";
Console.WriteLine($"Olá, {nome}!");
```

### Três Recursos Fundamentais neste Trecho:
1. **`Console.ReadLine()`**: pausa o programa, aguarda o usuário digitar uma linha de texto e pressionar `Enter`, e devolve o texto lido como `string?` (pode ser nulo caso o fluxo de entrada seja fechado com `Ctrl+Z`/`Ctrl+D`).
2. **Operador de Coalescência Nula (`??`)**: se o valor à esquerda (`Console.ReadLine()`) for `null`, ele entrega automaticamente o valor padrão à direita (`"visitante"`).
3. **Interpolação de Strings (`$"..."`)**: colocar o símbolo **`$`** imediatamente antes das aspas duplas permite injetar variáveis e expressões diretamente dentro do texto usando chaves `{nome}` ou `{media:F1}`, sem precisar concatenar com `+`.

---

## 2. Tomando Decisões com `if` e `else` e Operadores Relacionais (Página 4)

Uma estrutura condicional permite que o programa escolha entre caminhos diferentes conforme uma expressão booleana (`true` ou `false`):

```csharp
// 04 — Decisões com if / else (Figura 4)
int idade = 18;
if (idade >= 18)
{
    Console.WriteLine("Maior de idade");
}
else
{
    Console.WriteLine("Menor de idade");
}
```

| Operador em C# | Significado | Exemplo |
| :---: | :--- | :--- |
| `==` | **Igual a** (compara dois valores!) | `opcao == 1` |
| `!=` | **Diferente de** | `opcao != 4` |
| `>=` | **Maior ou igual a** | `idade >= 18` |
| `<=` | **Menor ou igual a** | `numero <= 5` |
| `>` e `<` | **Estritamente maior** / **Estritamente menor** | `media < 5.0` |

> **Atenção Clássica de Prova (Página 4):**
> Em C#, **`==` compara dois valores** (retorna `true` ou `false`), enquanto um único **`=` atribui/guarda um valor** dentro da variável!

---

## 3. Repetindo Ações Contadas com o Laço `for` (Página 4)

Quando sabemos de antemão **quantas repetições** queremos executar, o laço `for` reúne em uma única linha a **inicialização**, a **condição de parada** e o **incremento**:

```csharp
// 05 — Repetição com for: exibindo os números de 1 a 5 (Figura 5)
for (int numero = 1; numero <= 5; numero++)
{
    Console.WriteLine(numero);
}
```

- **1ª Parte (`int numero = 1`)**: executa uma única vez ao entrar no laço.
- **2ª Parte (`numero <= 5`)**: testada antes de cada volta; enquanto for `true`, o bloco executa.
- **3ª Parte (`numero++`)**: soma `1` à variável ao final de cada volta.

---

## 4. Mini Projeto Oficial: Calculadora de Média com `double.Parse`, `{media:F1}` e Ternário (Página 5)

Na Figura 8 do Tutorial Aula 1, combinamos entrada, conversão numérica, cálculo aritmético, formatação decimal e decisão:

```csharp
// 08 — Mini projeto: calculadora de média (Figura 8 — Prof. Antonio Izo Júnior)
Console.Write("Nota 1: ");
double nota1 = double.Parse(Console.ReadLine() ?? "0");

Console.Write("Nota 2: ");
double nota2 = double.Parse(Console.ReadLine() ?? "0");

double media = (nota1 + nota2) / 2;
Console.WriteLine($"Média: {media:F1}");
Console.WriteLine(media >= 7 ? "Aprovado" : "Estude mais");
```

### Detalhes Técnicos Cobrados em Prova:
- **`double.Parse(...)`**: converte o texto (`string`) digitado pelo usuário para número decimal (`double`). *(Cuidado: os parênteses em `(nota1 + nota2) / 2` são obrigatórios para somar antes de dividir!)*
- **Especificador de Formato `{media:F1}`**: o sufixo `:F1` (*Fixed-point 1*) formata o número real exibindo exatamente **1 casa decimal** (ex.: `7.5`). `:F2` exibiria 2 casas decimais.
- **Operador Condicional Ternário (`condicao ? valorSeVerdadeiro : valorSeFalso`)**:
  - Na expressão `media >= 7 ? "Aprovado" : "Estude mais"`, se `media >= 7` for `true`, devolve `"Aprovado"`; caso contrário, devolve `"Estude mais"`.
- **Solução Completa dos Desafios da Página 6 (3 Notas + Recuperação + Validação `0..10`)**:
  - Se `media >= 7.0` $\rightarrow$ `"Aprovado"`
  - Senão, se `media >= 5.0` (de 5 até menor que 7) $\rightarrow$ `"Recuperação"`
  - Senão (`media < 5.0`) $\rightarrow$ `"Reprovado"`

