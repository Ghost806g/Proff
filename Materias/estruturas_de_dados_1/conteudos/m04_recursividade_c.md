# Módulo 4 — Recursividade e Pilha de Chamadas (Call Stack) em C

Na linguagem C, uma função é **recursiva** quando chama a si mesma para resolver uma versão menor do problema. É a base direta dos métodos de ordenação sofisticados (**Merge Sort** e **Quick Sort**) e da **Busca Binária Recursiva**.

## 1. Os Dois Componentes Obrigatórios em C

1. **Caso Base (Condição de Parada)**: resolve o menor subproblema diretamente com `return`, sem realizar novas chamadas recursivas.
2. **Passo Recursivo**: invoca a própria função passando argumentos reduzidos que convergem obrigatoriamente para o caso base.

> **Atenção**: Se o caso base for omitido ou nunca for alcançado, cada chamada aloca um novo quadro de ativação (*Stack Frame*) na pilha de execução até esgotar a memória da Stack (**Stack Overflow**).

---

## 2. Como a Pilha de Chamadas (Call Stack) Funciona na Memória

Quando `fatorial(4)` executa em C:

```c
#include <stdio.h>

long long fatorial(int n) {
    if (n <= 1) {
        return 1; // Caso base
    }
    return n * fatorial(n - 1); // Passo recursivo
}
```

1. **Fase de Empilhamento (*Winding*)**:
   - `fatorial(4)` aguarda `4 * fatorial(3)`
   - `fatorial(3)` aguarda `3 * fatorial(2)`
   - `fatorial(2)` aguarda `2 * fatorial(1)`
   - `fatorial(1)` atinge o **Caso Base** (`n <= 1`) e retorna `1`.
2. **Fase de Desempilhamento (*Unwinding*)**:
   - `fatorial(2)` retorna `2 * 1 = 2`
   - `fatorial(3)` retorna `3 * 2 = 6`
   - `fatorial(4)` retorna `4 * 6 = 24`.

---

## 3. Recursividade Combinada com Ponteiros e Vetores em C

Como em C um vetor `int *V` é passado como ponteiro para o primeiro elemento, podemos avançar no vetor recursivamente passando **`V + 1`** e diminuindo o tamanho **`N - 1`**:

```c
#include <stdio.h>

// Soma todos os elementos do vetor usando ponteiro (V + 1) e recursao
int soma_vetor_rec(const int *V, int N) {
    if (N <= 0) {
        return 0; // Caso base: vetor vazio
    }
    return *V + soma_vetor_rec(V + 1, N - 1);
}

// Encontra o maior elemento de um vetor recursivamente
int maior_elemento_rec(const int *V, int N) {
    if (N == 1) {
        return *V; // Caso base: 1 unico elemento
    }
    int maior_do_resto = maior_elemento_rec(V + 1, N - 1);
    return (*V > maior_do_resto) ? *V : maior_do_resto;
}

// Busca Binaria Recursiva em vetor ordenado — Complexidade O(log N)
int busca_binaria_rec(const int *V, int inicio, int fim, int alvo) {
    if (inicio > fim) {
        return -1; // Caso base 1: elemento nao existe no vetor
    }
    int meio = inicio + (fim - inicio) / 2;
    if (V[meio] == alvo) {
        return meio; // Caso base 2: achou o elemento!
    }
    if (alvo < V[meio]) {
        return busca_binaria_rec(V, inicio, meio - 1, alvo); // Metade esquerda
    }
    return busca_binaria_rec(V, meio + 1, fim, alvo); // Metade direita
}

int main(void) {
    int V[6] = {4, 12, 21, 35, 48, 90};
    printf("Soma dos elementos: %d\n", soma_vetor_rec(V, 6));
    printf("Maior elemento: %d\n", maior_elemento_rec(V, 6));
    printf("Posicao do 35: %d\n", busca_binaria_rec(V, 0, 5, 35));
    return 0;
}
```

