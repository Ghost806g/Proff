# Módulo 6 — Algoritmo Insertion Sort (Ordenação por Inserção) em C

*(Baseado no material de Estrutura de Dados I — Prof. Luiz Guilherme G. F. Spolador / MULTIVIX)*

## 1. Conceito e Funcionamento

O **Insertion Sort** (ordenação por inserção) funciona exatamente como **ordenar cartas de baralho com as mãos**:
1. Você pega uma carta de cada vez (posição `i`, guardada em `aux = V[i]`).
2. Anda para o começo do array (`j = i` descendo até `0`) movimentando **uma posição para a frente (`V[j] = V[j - 1]`)** todas as cartas maiores que `aux`.
3. Insere `aux` na posição vaga (`V[j] = aux`), mantendo as cartas da mão sempre em ordem!

---

## 2. Código em C (Implementação Oficial dos Slides)

```c
#include <stdio.h>

void insertionSort(int *V, int N) {
    int i, j, aux;
    for (i = 1; i < N; i++) {
        aux = V[i];
        for (j = i; (j > 0) && (aux < V[j - 1]); j--)
            V[j] = V[j - 1];
        V[j] = aux;
    }
}

int main(void) {
    int V[5] = {23, 4, 67, -8, 21};
    insertionSort(V, 5);
    for (int i = 0; i < 5; i++) {
        printf("%d ", V[i]);
    }
    return 0;
}
```

---

## 3. Passo a Passo Detalhado com o Vetor `[23, 4, 67, -8, 21]`

- **Sem Ordenar**: `[23, 4, 67, -8, 21]`
- **`i = 1` (`aux = V[1] = 4`)**:
  - Compara com `V[0] = 23`: como `4 < 23`, desloca `23` para `V[1]` e insere `4` em `V[0]`.
  - Estado do array: **`[4, 23, 67, -8, 21]`**
- **`i = 2` (`aux = V[2] = 67`)**:
  - Compara com `V[1] = 23`: nenhum valor à esquerda é maior que `67` (**Manter**).
  - Estado do array: **`[4, 23, 67, -8, 21]`**
- **`i = 3` (`aux = V[3] = -8`)**:
  - `-8` é menor que `67`, `23` e `4`: desloca `4, 23, 67` uma posição para a direita (`V[1]=4, V[2]=23, V[3]=67`) e insere `-8` na posição vaga `V[0]`.
  - Estado do array: **`[-8, 4, 23, 67, 21]`**
- **`i = 4` (`aux = V[4] = 21`)**:
  - `21` é menor que `67` e `23` (mas maior que `4`): desloca `23` e `67` uma posição para a direita (`V[3]=23, V[4]=67`) e insere `21` na posição vaga `V[2]`.
  - Estado final (**Ordenado**): **`[-8, 4, 21, 23, 67]`**

---

## 4. Vantagens e Complexidade do Insertion Sort

### Vantagens Destacadas nos Slides:
1. **Fácil implementação**.
2. **Mais eficiente na prática** que a maioria dos algoritmos de ordem quadrática (supera o **Selection Sort** e o **Bubble Sort**).
3. **Um dos mais rápidos para conjuntos pequenos de dados** — superando inclusive o **Quick Sort** quando `N` é pequeno (por não ter overhead de chamadas recursivas).
4. **Estável**: não altera a ordem relativa de dados com chaves iguais (pois a condição do laço é estritamente `aux < V[j - 1]`).
5. **Online**: pode ordenar elementos **à medida que os recebe em tempo real**, sem precisar ter todo o conjunto de dados na memória antes de começar.

### Complexidade de Tempo (para `N` elementos):
- **Melhor caso — $O(N)$**: quando os elementos **já estão ordenados** (o laço interno `for (j = i; ...)` falha imediatamente na 1ª comparação).
- **Pior caso — $O(N^2)$**: quando os elementos estão ordenados na **ordem inversa** (cada novo elemento precisa deslocar todos os anteriores).
- **Caso médio — $O(N^2)$**.

