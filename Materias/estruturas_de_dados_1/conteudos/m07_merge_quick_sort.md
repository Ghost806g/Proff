# Módulo 7 — Aulas 7 e 8: Ordenação Sofisticada em C — Merge Sort e Quick Sort

*(Baseado integralmente na Aula 7 [Slides 10–18: Merge Sort] e na Aula 8 [Slides 1–16: Quick Sort] — Prof. Luiz Guilherme G. F. Spolador / MULTIVIX)*

---

## 1. Algoritmo Merge Sort (Ordenação por Intercalação — Aula 7, Slides 10–18)

- **Paradigma**: algoritmo **recursivo** baseado em **Dividir para Conquistar**. Parte do princípio de que é mais fácil ordenar conjuntos pequenos do que um grande.
- **Funcionamento**:
  1. Divide recursivamente o array ao meio até obter **$N$ arrays de 1 único elemento** cada.
  2. Combina (intercala) os pares de arrays ordenados usando um **array auxiliar `temp`** (alocado com `malloc` e liberado com `free`) até reconstruir um único array ordenado de `N` elementos.
- **Usa 2 funções**:
  - `mergeSort`: divide os dados em arrays cada vez menores.
  - `merge`: intercala os dados de forma ordenada em um array maior usando `temp`.

### Código Oficial em C do Merge Sort (Aula 7 — Slides 12 e 13)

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
        mergeSort(V, inicio, meio);     // Metade esquerda
        mergeSort(V, meio + 1, fim);    // Metade direita
        merge(V, inicio, meio, fim);    // Intercala as 2 metades ordenadas
    }
}
```

### Passo a Passo do Merge Sort com `[23, 4, 67, -8, 90, 54, 21]` (Slides 15–16)
1. **Divisão (`mergeSort`)**:
   - `[23, 4, 67, -8, 90, 54, 21]` → `[23, 4, 67, -8]` e `[90, 54, 21]`
   - → `[23, 4]`, `[67, -8]`, `[90, 54]`, `[21]`
   - → 7 vetores unitários: `[23]`, `[4]`, `[67]`, `[-8]`, `[90]`, `[54]`, `[21]`
2. **Intercalação (`merge`)**:
   - Nível 1: `[4, 23]`, `[-8, 67]`, `[54, 90]`, `[21]`
   - Nível 2: `[-8, 4, 23, 67]` e `[21, 54, 90]`
   - Nível 3 (`merge` final com `temp`): **`[-8, 4, 21, 23, 54, 67, 90]`**

### Complexidade, Vantagens e Desvantagens do Merge Sort (Slides 17–18)
- **Complexidade**: **$O(N \log N)$ em TODOS os casos** (melhor, médio e pior) — **sua eficiência NÃO depende da ordem inicial dos elementos!**
- **Dados de Prova (Slide 17)**:
  - No pior caso, o Merge Sort realiza cerca de **39% menos comparações** do que o Quick Sort no seu caso médio.
  - No melhor caso, realiza cerca de **metade do número de iterações** do seu pior caso.
- **Vantagem**: **Estável** (não altera a ordem relativa de chaves iguais).
- **Desvantagem**: **gasto extra de memória ($O(N)$)**, pois aloca um array auxiliar `temp` a cada chamada recursiva (numa otimização alternativa, pode-se usar um único array auxiliar para toda a execução).

---

## 2. Algoritmo Quick Sort (Ordenação por Partição — Aula 8 Completa, Slides 1–16)

- **Também conhecido como**: **Ordenação por Partição**.
- **Paradigma**: algoritmo **recursivo** baseado em **Dividir para Conquistar**, fundamentado no **Problema da Separação (*partition subproblem*)**.
- **Problema da Separação (*Partition Subproblem*)**:
  - Escolhe-se um elemento como **pivô** (no código do professor: `pivo = V[inicio]`).
  - Rearranja o vetor colocando **valores menores/iguais ao pivô à esquerda** e **valores maiores que o pivô à direita**.
  - Supondo que o pivô termine na posição `X`, o array fica dividido em **duas partições independentes**:
    - Esquerda: **`[0, ..., X - 1]`** (até 1 elemento antes do pivô = `pivo - 1`)
    - Direita: **`[X + 1, ..., N - 1]`** (de 1 elemento após o pivô = `pivo + 1` até o fim)
  - Aplica-se recursivamente a cada partição até que cada partição contenha apenas 1 elemento.
- **Usa 2 funções**:
  - `quickSort`: divide os dados em arrays cada vez menores.
  - `particiona`: calcula a posição definitiva do pivô e rearranja os dados.

### Código Oficial em C do Quick Sort (Aula 8 — Slides 7 e 8)

```c
#include <stdio.h>

int particiona(int *V, int inicio, int final) {
    int esq, dir, pivo, aux;
    esq = inicio;
    dir = final;
    pivo = V[inicio];
    while (esq < dir) {
        // Avanca posicao da esquerda enquanto V[esq] <= pivo
        while (esq <= final && V[esq] <= pivo)
            esq++;
        // Recua posicao da direita enquanto V[dir] > pivo
        while (dir >= 0 && V[dir] > pivo)
            dir--;
        // Se nao se cruzaram, troca V[esq] e V[dir]
        if (esq < dir) {
            aux = V[esq];
            V[esq] = V[dir];
            V[dir] = aux;
        }
    }
    // Coloca o pivo em sua posicao definitiva (dir)
    V[inicio] = V[dir];
    V[dir] = pivo;
    return dir;
}

void quickSort(int *V, int inicio, int fim) {
    int pivo;
    if (fim > inicio) {
        pivo = particiona(V, inicio, fim); // Separa os dados em 2 particoes
        quickSort(V, inicio, pivo - 1);    // Chama para a metade esquerda
        quickSort(V, pivo + 1, fim);       // Chama para a metade direita
    }
}
```

### Rastreio Passo a Passo EXATO de `particiona(V, 0, 6)` (Aula 8 — Slides 9 a 11)

Vetor inicial: `V = [23, 4, 67, -8, 90, 54, 21]` (índices `0` a `6`) → **`pivo = V[0] = 23`**, `esq = 0`, `dir = 6`.

| Fase no `while (esq < dir)` | Movimento de `esq` e `dir` | Ação Executada | Estado do Vetor `V` |
| :--- | :--- | :--- | :--- |
| **1ª Passada — Avança `esq`** | `V[0]=23 <= 23` (`esq=1`), `V[1]=4 <= 23` (`esq=2`), **`V[2]=67 > 23` (PARA em `esq=2`)** | Passa a comparar `dir` | `[23, 4, (67), -8, 90, 54, 21]` |
| **1ª Passada — Recua `dir`** | **`V[6]=21 <= 23` (PARA imediatamente em `dir=6`)** | Como `esq(2) < dir(6)`: **troca `V[2]` (`67`) e `V[6]` (`21`)** | **`[23, 4, 21, -8, 90, 54, 67]`** |
| **2ª Passada — Avança `esq`** | `V[2]=21 <= 23` (`esq=3`), `V[3]=-8 <= 23` (`esq=4`), **`V[4]=90 > 23` (PARA em `esq=4`)** | Passa a comparar `dir` | `[23, 4, 21, -8, (90), 54, 67]` |
| **2ª Passada — Recua `dir`** | `V[6]=67 > 23` (`dir=5`), `V[5]=54 > 23` (`dir=4`), `V[4]=90 > 23` (`dir=3`), **`V[3]=-8 <= 23` (PARA em `dir=3`)** | Como **`dir(3) < esq(4)`** (cruzaram!), **encerra o `while`!** | `[23, 4, 21, (-8), 90, 54, 67]` |
| **Posicionamento do Pivô** | `V[inicio] = V[dir]; V[dir] = pivo;` (troca `V[0]=23` com `V[3]=-8`) | **`23` vai definitivamente para o índice `3`!** Retorna `dir = 3`. | **`[-8, 4, 21, |23|, 90, 54, 67]`** |

### Chamadas Recursivas Seguintes (Aula 8 — Slides 12 e 13)
Após `particiona(V, 0, 6)` retornar `pivo = 3`, o vetor está dividido em:
- **Esquerda — `particiona(V, 0, 2)` sobre `[-8, 4, 21]`**:
  - `pivo = -8` permanece na posição `0` (`[-8]` | `[4, 21]`).
  - Depois `particiona(V, 1, 2)` sobre `[4, 21]`: `pivo = 4` fica na posição `1` e `[21]` já é unitário.
- **Direita — `particiona(V, 4, 6)` sobre `[90, 54, 67]`**:
  - `pivo = 90`: `esq` chega ao fim e `dir` fica em `6` (`67`); troca `V[4]=90` com `V[6]=67` → **`[67, 54, |90|]`** (`dir = 6`).
  - Depois `particiona(V, 4, 5)` sobre `[67, 54]`: `pivo = 67` troca com `54` → **`[54, |67|]`**.
- **Resultado Final Ordenado**: **`[-8, 4, 21, 23, 54, 67, 90]`** ✅

### Complexidade, Desvantagens e Vantagens do Quick Sort (Aula 8 — Slides 14 a 16)
- **Complexidade**:
  - **Melhor caso e Caso médio**: **$O(N \log N)$** (partições balanceadas ao meio).
  - **Pior caso**: **$O(N^2)$** — ocorre no **particionamento não balanceado**, quando o pivô divide o array de `N` elementos em uma partição com **`N - 1` elementos** e outra com **`0` elementos** em todos os níveis da recursão!
- **Desvantagens (Atenção Máxima para a Prova!)**:
  1. **NÃO é um algoritmo estável** (trocas longas entre `esq` e `dir` podem inverter chaves iguais).
  2. **Escolha do pivô é crítica**: com `pivo = V[inicio]`, o **pior caso ($O(N^2)$) acontece justamente quando o array JÁ ESTÁ ORDENADO!**
  3. Nesse cenário (array já ordenado / particionamento desbalanceado), o **Insertion Sort ($O(N)$) é muito mais eficiente do que o Quick Sort ($O(N^2)$)**!
- **Vantagem**: apesar do pior caso quadrático, na prática costuma ser a **melhor opção para ordenação de grandes conjuntos de dados** (rápido e sem precisar alocar vetor extra `malloc` como no Merge Sort).

---

## 3. Tabela Comparativa Definitiva dos 5 Algoritmos de Ordenação (Guia de Prova!)

| Algoritmo | Melhor Caso | Caso Médio | Pior Caso | Memória Extra | Estável? | Destaque de Prova (Slides Prof. Luiz Guilherme) |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Bubble Sort** (Aula 5) | $O(N)$ | $O(N^2)$ | $O(N^2)$ | $O(1)$ | ✅ Sim | Para cedo com `continua == 0`; didático, mas lento para grandes `N` |
| **Selection Sort** (Aula 5) | **$O(N^2)$** | $O(N^2)$ | $O(N^2)$ | $O(1)$ | ❌ Não | Independe da ordem inicial; **supera o Bubble Sort na prática** |
| **Insertion Sort** (Aula 7) | **$O(N)$** | $O(N^2)$ | $O(N^2)$ | $O(1)$ | ✅ **Sim (e Online)** | **Vence o Quick Sort** em conjuntos pequenos e em vetores já ordenados |
| **Merge Sort** (Aula 7) | **$O(N \log N)$** | **$O(N \log N)$** | **$O(N \log N)$** | **$O(N)$ (`malloc`)** | ✅ **Sim** | Garante $O(N \log N)$ sempre; ~39% menos comparações no pior caso que Quick médio |
| **Quick Sort** (Aula 8) | $O(N \log N)$ | $O(N \log N)$ | **$O(N^2)$** | $O(\log N)$ (pilha) | ❌ **Não** | Melhor na prática para grandes volumes; **pior caso $O(N^2)$ ocorre no vetor já ordenado** |
