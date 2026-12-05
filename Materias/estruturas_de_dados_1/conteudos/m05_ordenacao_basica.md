# Módulo 5 — Aula 5: Fundamentos de Ordenação, Bubble Sort e Selection Sort em C

*(Baseado integralmente na Aula 5 — Estruturas de Dados I — Prof. Luiz Guilherme G. F. Spolador / MULTIVIX)*

## 1. Fundamentos de Ordenação (Slides 2 a 11)

- **Ordenação**: ato de colocar um conjunto de dados em uma ordem predefinida (ex.: fora de ordem `5, 2, 1, 3, 4` → ordenado crescente `1, 2, 3, 4, 5` ou decrescente `5, 4, 3, 2, 1`).
- **Por que ordenar?**: torna o acesso aos dados muito mais eficiente (busca binária, intercalação/fusão, bancos de dados e geometria computacional dependem de dados ordenados).
- **Chave de ordenação**: é o **campo** do item utilizado para comparação (o valor de um array de inteiros ou o campo `nome` / `matricula` de uma `struct`).
- **Regras e Sentidos**:
  - **Numérica** (`1, 2, 3, 4, 5`) ou **Lexicográfica / Alfabética** (`Ana, André, Bianca, Ricardo`).
  - **Crescente** (`1..5` / `A..Z`) ou **Decrescente** (`5..1` / `Z..A`).

### Classificações Clássicas de Prova

| Critério | Tipo A | Tipo B |
| :--- | :--- | :--- |
| **Onde os dados cabem?** | **Ordenação Interna**: todo o conjunto cabe na **memória principal (RAM)**; qualquer elemento é acessado imediatamente. | **Ordenação Externa**: o conjunto **não cabe na RAM** e fica em memória secundária (arquivo em disco), acessado sequencialmente ou em grandes blocos. |
| **Chaves iguais mudam de posição?** | **Estável**: preserva a ordem relativa original de chaves iguais.<br>Entrada: `5a, 2, 5b, 3, 4, 1` → **`1, 2, 3, 4, 5a, 5b`** | **Não-Estável**: pode inverter a ordem relativa de chaves iguais.<br>Entrada: `5a, 2, 5b, 3, 4, 1` → **`1, 2, 3, 4, 5b, 5a`** |
| **Nível do método** | **Básicos**: fácil implementação; auxiliam o entendimento de métodos complexos (*Bubble, Selection, Insertion*). | **Sofisticados**: melhor desempenho para grandes volumes (*Merge Sort, Quick Sort*). |

---

## 2. Algoritmo Bubble Sort (Ordenação por Bolha) em C (Slides 12 a 19)

Remete à ideia de **bolhas flutuando em um tanque de água** em direção ao topo até encontrarem seu nível.

- **Funcionamento**: compara pares de valores **adjacentes** (`V[i]` e `V[i + 1]`) e troca se estiverem fora de ordem (`V[i] > V[i + 1]`).
- A cada iteração do `do-while`, o **maior valor restante** é empurrado uma posição por vez até o final (`fim - 1`), e então fazemos `fim--` porque aquele último elemento já está ordenado.
- O algoritmo para assim que faz uma passada completa sem nenhuma troca (`continua == 0`).

### Código Oficial em C (Slide 14)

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

### Tabela de Rastreio Passo a Passo (Teste de Mesa: `[23, 4, 67, -8, 21]`)

| Iteração `do-while` | Comparação (`V[i]` vs `V[i+1]`) | Ação | Vetor Resultante |
| :---: | :--- | :--- | :--- |
| **Início** | — | Vetor desordenado | `[23, 4, 67, -8, 21]` |
| **1ª (`fim=5`)** | `i=0`: `23 > 4` | **Trocar** (`continua=0`) | `[4, 23, 67, -8, 21]` |
| **1ª (`fim=5`)** | `i=1`: `23 < 67` | Manter | `[4, 23, 67, -8, 21]` |
| **1ª (`fim=5`)** | `i=2`: `67 > -8` | **Trocar** (`continua=2`) | `[4, 23, -8, 67, 21]` |
| **1ª (`fim=5`)** | `i=3`: `67 > 21` | **Trocar** (`continua=3`) → **`67` fixado!** | **`[4, 23, -8, 21, |67|]`** |
| **2ª (`fim=4`)** | `i=0`: `4 < 23` | Manter | `[4, 23, -8, 21, 67]` |
| **2ª (`fim=4`)** | `i=1`: `23 > -8` | **Trocar** (`continua=1`) | `[4, -8, 23, 21, 67]` |
| **2ª (`fim=4`)** | `i=2`: `23 > 21` | **Trocar** (`continua=2`) → **`23` fixado!** | **`[4, -8, 21, |23, 67|]`** |
| **3ª (`fim=3`)** | `i=0`: `4 > -8` | **Trocar** (`continua=0`) | `[-8, 4, 21, 23, 67]` |
| **3ª (`fim=3`)** | `i=1`: `4 < 21` | Manter (`continua` permanece `0`!) → **FIM!** | **`[-8, 4, 21, 23, 67]`** |

### Complexidade, Vantagens e Desvantagens do Bubble Sort
- **Melhor caso**: **$O(N)$** — os elementos já estão ordenados (faz 1 varredura sem trocas e sai pois `continua == 0`).
- **Caso médio**: **$O(N^2)$**.
- **Pior caso**: **$O(N^2)$** — elementos ordenados na ordem inversa.
- **Vantagens**: simples, estável, fácil entendimento e um dos métodos mais difundidos para raciocínio algorítmico.
- **Desvantagens**: não é eficiente; desempenho cai drasticamente conforme `N` cresce (muitas trocas sucessivas).

---

## 3. Algoritmo Selection Sort (Ordenação por Seleção) em C (Slides 20 a 26)

A cada passo `i`, divide logicamente o array em duas regiões: **parte já ordenada à esquerda** (`0..i-1`) e **parte não ordenada à direita** (`i..N-1`). Procura o **índice `menor`** no restante do array e faz **no máximo 1 troca por iteração** (`if (i != menor)`).

### Código Oficial em C (Slide 22)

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

### Tabela de Rastreio Passo a Passo (Teste de Mesa: `[23, 4, 67, -8, 21]`)

| Passo (`i`) | Valor atual `V[i]` | Menor encontrado em `i+1..4` | Ação (`if i != menor`) | Vetor Resultante |
| :---: | :---: | :--- | :--- | :--- |
| **Início** | — | — | Vetor desordenado | `[23, 4, 67, -8, 21]` |
| **`i = 0`** | `23` | `V[3] = -8` (`menor = 3`) | **Trocar** `V[0]` ↔ `V[3]` | **`[-8| , 4, 67, 23, 21]`** |
| **`i = 1`** | `4` | Nenhum menor que `4` (`menor = 1`) | Manter (`i == menor`) | **`[-8, 4| , 67, 23, 21]`** |
| **`i = 2`** | `67` | `V[4] = 21` (`menor = 4`) | **Trocar** `V[2]` ↔ `V[4]` | **`[-8, 4, 21| , 23, 67]`** |
| **`i = 3`** | `23` | Nenhum menor que `23` (`menor = 3`) | Manter (`i == menor`) → **FIM!** | **`[-8, 4, 21, 23, 67]`** |

### Complexidade, Vantagens e Desvantagens do Selection Sort
- **Complexidade**: **sempre $O(N^2)$** (melhor, médio e pior caso) — sua eficiência **não depende da ordem inicial** dos elementos, pois o laço interno `for (j = i + 1; j < N; j++)` sempre percorre todo o restante do vetor.
- **Vantagens**: simples de implementar, **não requer memória adicional** ($O(1)$) e, na prática, **quase sempre supera o Bubble Sort** porque realiza muito menos trocas/movimentações em memória (no máximo $N - 1$ trocas).
- **Desvantagens**: eficiência cai drasticamente para grandes volumes de dados e **não é estável** na versão padrão.

---

## 4. Comparativo Direto para a Prova: Bubble Sort vs Selection Sort

| Aspecto | Bubble Sort | Selection Sort |
| :--- | :--- | :--- |
| **Estratégia** | Troca pares adjacentes empurrando o **maior** para o fim | Seleciona o **menor** restante e coloca na posição `i` |
| **Melhor Caso (já ordenado)** | **$O(N)$** (para na 1ª passada se `continua == 0`) | **$O(N^2)$** (sempre varre tudo até `N - 1`) |
| **Caso Médio e Pior Caso** | $O(N^2)$ | $O(N^2)$ |
| **Desempenho na Prática** | Mais lento (muitas trocas) | **Superior ao Bubble Sort** (no máximo $N-1$ trocas) |
| **Estável?** | ✅ Sim | ❌ Não (na versão clássica) |
| **Memória Extra** | $O(1)$ (in-place) | $O(1)$ (in-place) |
