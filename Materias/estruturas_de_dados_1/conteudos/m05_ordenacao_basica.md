# Módulo 5 — Conceitos de Ordenação, Bubble Sort e Selection Sort em C

*(Baseado no material de Estrutura de Dados I — Prof. Luiz Guilherme G. F. Spolador / MULTIVIX)*

## 1. Fundamentos de Ordenação

- **Ordenação**: ato de colocar um conjunto de dados em uma ordem predefinida (ex.: fora de ordem `5, 2, 1, 3, 4` → ordenado crescente `1, 2, 3, 4, 5` ou decrescente `5, 4, 3, 2, 1`).
- **Chave de ordenação**: é o **campo** do item utilizado para comparação (o próprio número em um `int V[]`, ou o campo `nome` / `matricula` de uma `struct Aluno`).
- **Tipos de regra**: **Numérica** (`1, 2, 3, 4, 5`) ou **Lexicográfica / Alfabética** (`Ana, André, Bianca, Ricardo`).
- **Ordenação Interna vs Externa**:
  - **Interna**: todo o conjunto de dados cabe na memória principal (**RAM**) e qualquer elemento é acessado imediatamente.
  - **Externa**: o conjunto não cabe na RAM e fica em memória secundária (disco/arquivo), sendo lido em blocos.
- **Ordenação Estável vs Não-Estável**:
  - Um algoritmo é **estável** se **preserva a ordem relativa original de elementos com chaves iguais**.
  - Exemplo dos slides: dado `5a, 2, 5b, 3, 4, 1` (onde `5a` e `5b` valem `5`):
    - Resultado **estável**: `1, 2, 3, 4, 5a, 5b` (`5a` continua antes de `5b`).
    - Resultado **não-estável**: `1, 2, 3, 4, 5b, 5a` (trocou a ordem relativa dos iguais).

---

## 2. Algoritmo Bubble Sort (Ordenação por Bolha) em C

Compara pares de valores adjacentes (`V[i]` e `V[i+1]`) e os troca de lugar se estiverem fora de ordem (`V[i] > V[i+1]`). O maior valor "flutua" como uma bolha até a última posição da porção não ordenada a cada iteração do laço `do-while`.

### Código em C (Implementação Oficial dos Slides)

```c
#include <stdio.h>

void bubbleSort(int *V, int N) {
    int i, continua, aux, fim = N;
    do {
        continua = 0;
        for (i = 0; i < fim - 1; i++) {
            if (V[i] > V[i + 1]) {
                aux = V[i];
                V[i] = V[i + 1];
                V[i + 1] = aux;
                continua = i;
            }
        }
        fim--;
    } while (continua != 0);
}
```

### Passo a Passo Completo com o Vetor `[23, 4, 67, -8, 21]`

- **Sem ordenar**: `[23, 4, 67, -8, 21]`
- **1ª Iteração `do-while`** (leva o maior valor `67` até a última posição):
  - `i = 0`: compara `23` e `4` (`23 > 4` → **Trocar**) $\implies$ `[4, 23, 67, -8, 21]`
  - `i = 1`: compara `23` e `67` (`23 < 67` → **Manter**) $\implies$ `[4, 23, 67, -8, 21]`
  - `i = 2`: compara `67` e `-8` (`67 > -8` → **Trocar**) $\implies$ `[4, 23, -8, 67, 21]`
  - `i = 3`: compara `67` e `21` (`67 > 21` → **Trocar**) $\implies$ **Final 1ª iteração**: `[4, 23, -8, 21, 67]`
- **2ª Iteração `do-while`** (leva o 2º maior valor `23` até a penúltima posição):
  - `i = 0`: compara `4` e `23` (`4 < 23` → **Manter**) $\implies$ `[4, 23, -8, 21, 67]`
  - `i = 1`: compara `23` e `-8` (`23 > -8` → **Trocar**) $\implies$ `[4, -8, 23, 21, 67]`
  - `i = 2`: compara `23` e `21` (`23 > 21` → **Trocar**) $\implies$ **Final 2ª iteração**: `[4, -8, 21, 23, 67]`
- **3ª Iteração `do-while`**:
  - `i = 0`: compara `4` e `-8` (`4 > -8` → **Trocar**) $\implies$ `[-8, 4, 21, 23, 67]`
  - `i = 1`: compara `4` e `21` (`4 < 21` → **Manter**) $\implies$ **Final 3ª iteração**: `[-8, 4, 21, 23, 67]`
- **4ª Iteração `do-while`**:
  - `i = 0`: compara `-8` e `4` (`-8 < 4` → **Manter**). Nenhuma troca ocorreu (`continua == 0`) → **Ordenação concluída!**

### Complexidade, Vantagens e Desvantagens do Bubble Sort
- **Melhor caso**: $O(N)$ (elementos já estão ordenados; faz 1 varredura e para pois `continua == 0`).
- **Pior caso**: $O(N^2)$ (elementos ordenados na ordem inversa).
- **Caso médio**: $O(N^2)$.
- **Vantagens**: simples, estável e fácil de implementar.
- **Desvantagens**: ineficiente para vetores grandes (muitas trocas em memória).

---

## 3. Algoritmo Selection Sort (Ordenação por Seleção) em C

A cada passo `i`, procura o **índice `menor`** no restante não ordenado do array (`j = i + 1` até `N - 1`) e realiza **uma única troca** entre `V[i]` e `V[menor]` (se `i != menor`).

### Código em C (Implementação Oficial dos Slides)

```c
#include <stdio.h>

void selectionSort(int *V, int N) {
    int i, j, menor, troca;
    for (i = 0; i < N - 1; i++) {
        menor = i;
        for (j = i + 1; j < N; j++) {
            if (V[j] < V[menor])
                menor = j;
        }
        if (i != menor) {
            troca = V[i];
            V[i] = V[menor];
            V[menor] = troca;
        }
    }
}
```

### Passo a Passo Completo com o Vetor `[23, 4, 67, -8, 21]`

- **Sem ordenar**: `[23, 4, 67, -8, 21]`
- **`i = 0`** (`V[0] = 23`): menor valor no restante é `V[3] = -8` (`V[3] < V[0]` → **Trocar** `V[0]` com `V[3]`) $\implies$ `[-8, 4, 67, 23, 21]`
- **`i = 1`** (`V[1] = 4`): nenhuma posição à frente é menor que `4` (**Manter**) $\implies$ `[-8, 4, 67, 23, 21]`
- **`i = 2`** (`V[2] = 67`): menor valor à frente é `V[4] = 21` (`V[4] < V[2]` → **Trocar** `V[2]` com `V[4]`) $\implies$ `[-8, 4, 21, 23, 67]`
- **`i = 3`** (`V[3] = 23`): nenhuma posição à frente é menor que `23` (**Manter**) $\implies$ **Ordenado**: `[-8, 4, 21, 23, 67]`

### Complexidade, Vantagens e Desvantagens do Selection Sort
- **Complexidade**: **sempre $O(N^2)$** (melhor, médio e pior caso), pois a busca pelo menor sempre percorre o restante do array independentemente da ordem inicial.
- **Vantagens**: simples, não requer memória adicional ($O(1)$) e na prática **quase sempre supera o Bubble Sort** porque realiza no máximo $N - 1$ trocas!
- **Desvantagens**: $O(N^2)$ para grandes volumes de dados e não é estável na implementação padrão.

