# Módulo 1 — Ponteiros, Operadores (`&` e `*`), Aritmética e Passagem por Referência em C

*(Baseado no material de Estrutura de Dados I — Prof. Luiz Guilherme G. F. Spolador / MULTIVIX)*

## 1. O que são Ponteiros e por que usá-los?

Ponteiros são um dos recursos mais poderosos e essenciais da **linguagem C**. Diferente das variáveis comuns (que armazenam um número `int` ou caractere `char`), **ponteiros são variáveis especiais que armazenam o endereço de memória de outra variável**. Dizemos que um ponteiro *"aponta"* para uma variável.

### Por que não acessar a variável diretamente?
1. **Eficiência**: permitem manipulação direta da memória RAM, gerando códigos muito mais rápidos em operações com vetores, matrizes e alocação dinâmica.
2. **Flexibilidade**: diferentes partes e funções do programa podem acessar e modificar o mesmo dado na memória sem criar cópias pesadas.
3. **Passagem por Referência**: em C, ponteiros são a **única forma** de permitir que uma função modifique o valor original de uma variável declarada em outra função (como na função `swap`).

---

## 2. Operadores Essenciais (`&` e `*`) e Tipagem de Ponteiros

Para trabalhar com ponteiros em C, usamos dois operadores fundamentais:

- **`&` (Operador de Endereço)**: retorna o endereço de memória onde uma variável está guardada (ex.: `&idade`).
- **`*` (Operador de Referência ou Indireção/Desreferenciação)**:
  - **Na declaração** (`int *ptr;`): indica ao compilador que `ptr` é uma variável do tipo ponteiro.
  - **No uso** (`*ptr = 30;` ou `printf("%d", *ptr);`): acessa ou modifica o **conteúdo/valor** armazenado no endereço de memória para o qual o ponteiro aponta.

### Por que ponteiros têm tipo (`int *`, `char *`, `double *`) se todo endereço é apenas um número?
Porque o **tipo informa ao compilador quantos bytes o dado original ocupa na memória** ao ler/escrever com `*ptr` e ao avançar endereços na aritmética de ponteiros:
- `char *` sabe que aponta para **1 byte**.
- `int *` sabe que aponta para um bloco de **4 bytes** (nas arquiteturas 32/64 bits atuais).
- `double *` sabe que aponta para um bloco de **8 bytes**.

### Exemplo Clássico: Variável `idade` e Ponteiro `ptr_idade`

```c
#include <stdio.h>

int main(void) {
    int idade = 25;       // Uma variavel comum
    int *ptr_idade;       // 1. Declarando um ponteiro para um inteiro

    ptr_idade = &idade;   // 2. Atribuindo o ENDERECO de 'idade' ao ponteiro

    // Imprime o endereco de memoria da variavel 'idade'
    printf("Endereco da variavel 'idade': %p\n", (void *)&idade);

    // Imprime o valor armazenado no ponteiro (que e o endereco de 'idade')
    printf("Valor do ponteiro 'ptr_idade': %p\n", (void *)ptr_idade);

    // Imprime o valor da variavel 'idade' da forma tradicional
    printf("Valor de 'idade': %d\n", idade);

    // 3. Usando o operador '*' para ACESSAR O VALOR apontado pelo ponteiro
    printf("Valor apontado por 'ptr_idade': %d\n", *ptr_idade);

    // Modificando o valor de 'idade' atraves do ponteiro
    *ptr_idade = 30;
    printf("\nValor de 'idade' foi alterado para: %d\n", idade);

    return 0;
}
```

---

## 3. Operações com Ponteiros (Aritmética, Comparação e Operações Inválidas)

- **Atribuição (`p1 = p2;`)**: faz com que `p1` aponte exatamente para o mesmo endereço de memória que `p2`.
- **Aritmética (Soma e Subtração — `ptr++`, `ptr + 1`, `ptr - 1`)**:
  - `ptr++` ou `ptr + 1` **NÃO soma 1 byte puro ao endereço**! Ele avança o ponteiro para o **próximo elemento do seu tipo** ($\text{endereço} + 1 \times \text{sizeof}(\text{tipo})$).
  - Se for `int *`, avança **4 bytes**; se for `double *`, avança **8 bytes**.
- **Comparação (`==`, `!=`, `>`, `<`)**: podemos verificar se dois ponteiros apontam para o mesmo endereço (`==`), endereços distintos (`!=`) ou qual posição de memória é mais alta/baixa dentro de um mesmo vetor (`>`, `<`).
- **Operações Inválidas em C**: **NÃO é possível multiplicar, dividir ou somar dois ponteiros** (`p1 + p2`, `p1 * p2`, `p1 / p2` geram erro de compilação).

---

## 4. Ponteiros para Vetores e Matrizes Contíguas

O nome de um vetor em C é essencialmente um **ponteiro constante para o seu primeiro elemento**:

$$\texttt{ptr = vet;} \iff \texttt{ptr = \&vet[0];} \quad \text{e} \quad \texttt{vet[i]} \iff \texttt{*(ptr + i)}$$

### Exemplo 1: Percorrendo um Vetor com `*(ptr_num + i)` e com `ptr_num++`

```c
#include <stdio.h>

int main(void) {
    int numeros[5] = {10, 20, 30, 40, 50};
    int *ptr_num = numeros; // Aponta para o primeiro elemento (&numeros[0])
    int i;

    printf("Percorrendo o vetor usando *(ptr_num + i):\n");
    for (i = 0; i < 5; i++) {
        printf("Elemento %d: %d\n", i, *(ptr_num + i));
    }

    printf("\nPercorrendo novamente incrementando o proprio ponteiro (ptr_num++):\n");
    ptr_num = numeros; // Reinicia o ponteiro para o inicio do vetor
    for (i = 0; i < 5; i++) {
        printf("Valor: %d (no endereco %p)\n", *ptr_num, (void *)ptr_num);
        ptr_num++; // Move o ponteiro para o PROXIMO inteiro (+4 bytes) na memoria
    }

    return 0;
}
```

### Exemplo 2: Eficiência ao Zerar uma Matriz $50 \times 50$ com Ponteiro Linear

Para o computador, uma matriz bidimensional `int matriz[50][50]` é armazenada como um **bloco contínuo e linear de 2500 inteiros na memória**. Percorrê-la com um único ponteiro `int *ptr = &matriz[0][0];` evita o cálculo de índice duplo `matriz[i][j]` a cada iteração:

```c
#include <stdio.h>

#define LINS 50
#define COLS 50

int main(void) {
    int matriz[LINS][COLS];
    int *ptr = &matriz[0][0]; // Ponteiro para o primeiro elemento da matriz
    int i;

    // Percorre 2500 elementos contiguos com um simples incremento de ponteiro
    for (i = 0; i < LINS * COLS; i++) {
        *ptr = 0;
        ptr++;
    }

    printf("Matriz 50x50 zerada com sucesso usando ponteiro linear!\n");
    return 0;
}
```

---

## 5. Ponteiros para Estruturas (`struct`) e Operador Seta (`->`)

Para acessar os membros de uma `struct` através de um ponteiro, usamos o **operador `->` (seta)**, que é um atalho direto para `(*ponteiro).membro`:

```c
#include <stdio.h>
#include <string.h>

struct Aluno {
    char nome[50];
    int matricula;
};

int main(void) {
    struct Aluno joao;
    struct Aluno *ptr_aluno;

    ptr_aluno = &joao; // Ponteiro aponta para a struct 'joao'

    // Acessando e modificando os membros via ponteiro com o operador ->
    strcpy(ptr_aluno->nome, "Joao da Silva");
    ptr_aluno->matricula = 12345;

    printf("Nome do aluno: %s\n", ptr_aluno->nome);
    printf("Matricula: %d\n", ptr_aluno->matricula);
    // A linha ptr_aluno->matricula e equivalente a (*ptr_aluno).matricula

    return 0;
}
```

---

## 6. Ponteiros para Ponteiros (`**`) — Níveis de Indireção

Como um ponteiro também é uma variável na memória, ele possui seu próprio endereço. Um **ponteiro para ponteiro (`int **pp_x`)** armazena o endereço de outro ponteiro (`int *p_x`):

```c
#include <stdio.h>

int main(void) {
    int x = 100;
    int *p_x = &x;     // p_x aponta para x
    int **pp_x = &p_x; // pp_x aponta para p_x

    printf("Valor de x: %d\n", x);
    printf("Valor de x acessado por *p_x: %d\n", *p_x);
    printf("Valor de x acessado por **pp_x (dupla desreferencia): %d\n", **pp_x);

    printf("\nEndereco de x (&x): %p\n", (void *)&x);
    printf("Endereco de x guardado em p_x: %p\n", (void *)p_x);
    printf("Endereco de p_x (&p_x): %p\n", (void *)&p_x);
    printf("Endereco de p_x guardado em pp_x: %p\n", (void *)pp_x);

    return 0;
}
```

---

## 7. Passagem por Referência em Funções: `swap_errado` vs `swap_correto`

Por padrão, C usa **passagem por valor**: a função recebe apenas uma **cópia** das variáveis, e nada muda na função `main`. Para alterar as variáveis originais, passamos seus **endereços (`&n1, &n2`)** para parâmetros ponteiros (`int *ptr_a, int *ptr_b`):

```c
#include <stdio.h>

// Funcao que NAO FUNCIONA (passagem por valor: altera apenas copias locais)
void swap_errado(int a, int b) {
    int temp = a;
    a = b;
    b = temp;
}

// Funcao que FUNCIONA (passagem por referencia: manipula os enderecos originais)
void swap_correto(int *ptr_a, int *ptr_b) {
    int temp = *ptr_a;
    *ptr_a = *ptr_b;
    *ptr_b = temp;
}

int main(void) {
    int n1 = 10, n2 = 20;

    printf("Valores iniciais: n1=%d, n2=%d\n", n1, n2);
    swap_errado(n1, n2);
    printf("Apos swap_errado: n1=%d, n2=%d (Nada mudou!)\n", n1, n2);

    printf("\n--- Usando ponteiros (Passagem por Referencia) ---\n");
    swap_correto(&n1, &n2);
    printf("Apos swap_correto(&n1, &n2): n1=%d, n2=%d (Funcionou!)\n", n1, n2);

    return 0;
}
```

---

## 8. Guia Rápido de Revisão para a Prova (Aula 6 — Parte 1)

### Tabela Resumo: O que Pode e o que NÃO Pode com Ponteiros em C

| Operação | Exemplo em C | Válida? | O que faz na Memória |
| :--- | :--- | :---: | :--- |
| **Obter endereço** | `p = &x;` | ✅ Sim | Guarda o endereço RAM de `x` dentro de `p` |
| **Desreferenciar (Indireção)** | `*p = 30;` | ✅ Sim | Vai até o endereço guardado em `p` e altera o valor lá |
| **Atribuição entre ponteiros** | `p1 = p2;` | ✅ Sim | Faz `p1` apontar para o mesmo endereço de `p2` |
| **Aritmética com inteiro** | `ptr++` / `ptr + 2` | ✅ Sim | Avança `1 × sizeof(tipo)` (`char*`: +1B, `int*`: +4B, `double*`: +8B) |
| **Comparação relacional** | `p1 == p2`, `p1 < p2` | ✅ Sim | Compara se apontam para o mesmo endereço ou posição mais alta/baixa |
| **Acesso a campo de `struct`** | `ptr->matricula` | ✅ Sim | Atalho exato para `(*ptr).matricula` |
| **Dupla indireção** | `**pp_x` | ✅ Sim | Acessa o valor original passando por `pp_x` → `p_x` → `x` |
| **Somar / Multiplicar / Dividir dois ponteiros** | `p1 + p2`, `p1 * p2`, `p1 / p2` | ❌ **PROIBIDO** | **Erro de compilação!** Não faz sentido somar ou multiplicar endereços |

### Pegadinhas Clássicas de Prova (Atenção!)
1. **Nome de vetor já é endereço**: `ptr = vet;` é idêntico a `ptr = &vet[0];` (não precisa de `&` no nome do vetor).
2. **Parênteses obrigatórios sem seta**: `(*ptr_aluno).matricula` funciona; `*ptr_aluno.matricula` **dá erro** porque o ponto (`.`) tem precedência maior que `*`.
3. **Passagem por valor vs referência**: sem `*` nos parâmetros e sem `&` na chamada (`swap_correto(&n1, &n2)`), a função altera apenas cópias locais e `n1`/`n2` na `main` permanecem intactos.
4. **Matriz contígua na RAM**: `int matriz[50][50]` ocupa um único bloco linear de `2500` inteiros; percorrê-la com `int *ptr = &matriz[0][0]` e `ptr++` elimina o cálculo de índice bidimensional a cada iteração.


