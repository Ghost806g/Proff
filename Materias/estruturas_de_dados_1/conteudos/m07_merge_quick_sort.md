# Módulo 7 — Ordenação Sofisticada e Recursiva em C: Merge Sort e Quick Sort

*(Baseado no material de Estrutura de Dados I — Prof. Luiz Guilherme G. F. Spolador / MULTIVIX)*

## 1. Algoritmo Merge Sort (Ordenação por Intercalação)

- **Ideia central**: algoritmo **recursivo** que aplica **Dividir para Conquistar**. Parte do princípio de que é muito mais fácil ordenar conjuntos pequenos do que um conjunto grande.
- **Funcionamento**:
  1. Divide recursivamente o array em duas metades até que cada parte tenha **apenas 1 elemento**.
  2. Combina (intercala) dois sub-arrays ordenados usando a função `merge` e um **array auxiliar `temp`** alocado dinamicamente com `malloc`, até reconstruir o array completo ordenado.

---

## 2. Código em C do Merge Sort (Implementação Oficial dos Slides)

O algoritmo usa **2 funções** (`mergeSort` para dividir e `merge` para intercalar com `malloc` e `free`):

```c
#include <stdio.h>
#include <stdlib.h>
#include <math.h>

void merge(int *V, int inicio, int meio, int fim) {
    int *temp, p1, p2, tamanho, i, j, k;
    int fim1 = 0, fim2 = 0;
    tamanho = fim - inicio + 1;
    p1 = inicio;
    p2 = meio + 1;
    temp = (int *) malloc(tamanho * sizeof(int));

    if (temp != NULL) {
        for (i = 0; i < tamanho; i++) {
            // Combinar ordenando enquanto nenhum dos dois sub-vetores acabou
            if (!fim1 && !fim2) {
                if (V[p1] < V[p2])
                    temp[i] = V[p1++];
                else
                    temp[i] = V[p2++];

                // Vetor acabou?
                if (p1 > meio) fim1 = 1;
                if (p2 > fim)  fim2 = 1;
            } else {
                // Copia o que sobrar do sub-vetor que ainda tem elementos
                if (!fim1)
                    temp[i] = V[p1++];
                else
                    temp[i] = V[p2++];
            }
        }
        // Copiar do array auxiliar temp para o array original V
        for (j = 0, k = inicio; j < tamanho; j++, k++)
            V[k] = temp[j];
    }
    free(temp);
}

void mergeSort(int *V, int inicio, int fim) {
    int meio;
    if (inicio < fim) {
        meio = floor((inicio + fim) / 2);
        mergeSort(V, inicio, meio);     // Chama a funcao para a metade esquerda
        mergeSort(V, meio + 1, fim);    // Chama a funcao para a metade direita
        merge(V, inicio, meio, fim);    // Combina as 2 metades de forma ordenada
    }
}
```

---

## 3. Passo a Passo do Merge Sort com `[23, 4, 67, -8, 90, 54, 21]`

1. **Fase de Divisão (`mergeSort`) — divide até ter $N$ arrays de 1 elemento**:
   - `[23, 4, 67, -8, 90, 54, 21]` (meio = índice 3, valor `-8`)
   - Divide em `[23, 4, 67, -8]` e `[90, 54, 21]`
   - Divide em `[23, 4]`, `[67, -8]`, `[90, 54]`, `[21]`
   - Folhas unitárias: `[23]`, `[4]`, `[67]`, `[-8]`, `[90]`, `[54]`, `[21]`
2. **Fase de Intercalação (`merge`) — combina ordenando**:
   - 1º nível de `merge`: `[4, 23]`, `[-8, 67]`, `[54, 90]` e `[21]`
   - 2º nível de `merge`: intercala `[4, 23]` com `[-8, 67]` $\implies$ **`[-8, 4, 23, 67]`**; intercala `[54, 90]` com `[21]` $\implies$ **`[21, 54, 90]`**
   - 3º nível (`merge` final): intercala `[-8, 4, 23, 67]` com `[21, 54, 90]` no vetor auxiliar `temp`:
     - Resultado final ordenado: **`[-8, 4, 21, 23, 54, 67, 90]`**

---

## 4. Complexidade, Vantagens e Desvantagens do Merge Sort

- **Complexidade**: **$O(N \log N)$ em todos os casos** (melhor, médio e pior). Sua eficiência **não depende da ordem inicial** dos elementos!
  - No pior caso, realiza cerca de **39% menos comparações** do que o Quick Sort em seu caso médio.
  - No melhor caso, realiza cerca de **metade do número de iterações** do seu pior caso.
- **Vantagens**: **Estável** (não altera a ordem de chaves iguais) e tempo $O(N \log N)$ garantido.
- **Desvantagens**: gasto extra de memória ($O(N)$) para o array auxiliar `temp` alocado a cada intercalação.

---

## 5. Quick Sort em C e Quadro Comparativo Geral

O **Quick Sort** também usa recursão e Divisão e Conquista, mas particiona o próprio array *in-place* ao redor de um **pivô**:

```c
void trocar(int *a, int *b) {
    int aux = *a;
    *a = *b;
    *b = aux;
}

int particionar(int *V, int inicio, int fim) {
    int pivo = V[fim];
    int i = inicio - 1;
    for (int j = inicio; j < fim; j++) {
        if (V[j] <= pivo) {
            i++;
            trocar(&V[i], &V[j]);
        }
    }
    trocar(&V[i + 1], &V[fim]);
    return i + 1;
}

void quickSort(int *V, int inicio, int fim) {
    if (inicio < fim) {
        int p = particionar(V, inicio, fim);
        quickSort(V, inicio, p - 1);
        quickSort(V, p + 1, fim);
    }
}
```

| Algoritmo | Melhor Caso | Caso Médio | Pior Caso | Memória Extra | Estável? |
|---|---|---|---|---|---|
| **Bubble Sort** | $O(N)$ | $O(N^2)$ | $O(N^2)$ | $O(1)$ | Sim |
| **Selection Sort** | $O(N^2)$ | $O(N^2)$ | $O(N^2)$ | $O(1)$ | Não |
| **Insertion Sort** | $O(N)$ | $O(N^2)$ | $O(N^2)$ | $O(1)$ | Sim (e Online) |
| **Merge Sort** | $O(N \log N)$ | $O(N \log N)$ | $O(N \log N)$ | $O(N)$ (`malloc`) | Sim |
| **Quick Sort** | $O(N \log N)$ | $O(N \log N)$ | $O(N^2)$ | $O(\log N)$ | Não |

