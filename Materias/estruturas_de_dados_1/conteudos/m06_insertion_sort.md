# Módulo 6 — Aula 7 (Parte 1): Algoritmo Insertion Sort em C

*(Baseado integralmente na Aula 7 — Slides 1 a 9 — Prof. Luiz Guilherme G. F. Spolador / MULTIVIX)*

## 1. Conceito e Analogia das Cartas de Baralho (Slides 2 e 3)

O **Insertion Sort** (ordenação por inserção) funciona exatamente como **organizar cartas de baralho na mão**:
1. Você assume que a primeira carta (`V[0]`) já forma uma mão ordenada de 1 carta.
2. A cada iteração `i` (`i = 1` até `N - 1`), você pega a próxima carta (`aux = V[i]`).
3. Anda **para o começo do array** (`j = i` descendo até `0`) empurrando **uma posição para a frente (`V[j] = V[j - 1]`)** todas as cartas maiores do que `aux`.
4. Assim que encontra uma carta menor ou igual a `aux` (ou chega em `j == 0`), encaixa `aux` na posição vaga (`V[j] = aux`).

> **Detalhe Crucial**: o Insertion Sort **não faz trocas completas de 3 linhas** a cada passo — ele faz **deslocamentos simples** (`V[j] = V[j - 1]`) e só grava `aux` uma única vez ao final do laço interno!

---

## 2. Código Oficial em C (Slide 4)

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
    printf("\n");
    return 0;
}
```

---

## 3. Tabela de Rastreio Passo a Passo (Teste de Mesa: `[23, 4, 67, -8, 21]`)

| Iteração (`i`) | Carta pega (`aux = V[i]`) | Elementos maiores deslocados para a frente (`V[j] = V[j-1]`) | Onde `aux` é inserido | Vetor após a iteração |
| :---: | :---: | :--- | :---: | :--- |
| **Início** | — | — | — | `[23, 4, 67, -8, 21]` |
| **`i = 1`** | `aux = 4` | `23` vai para `V[1]` | `V[0] = 4` | **`[4, 23| , 67, -8, 21]`** |
| **`i = 2`** | `aux = 67` | Nenhum (`67 < 23` é falso na 1ª checagem!) | `V[2] = 67` | **`[4, 23, 67| , -8, 21]`** |
| **`i = 3`** | `aux = -8` | `67 → V[3]`, `23 → V[2]`, `4 → V[1]` | `V[0] = -8` | **`[-8, 4, 23, 67| , 21]`** |
| **`i = 4`** | `aux = 21` | `67 → V[4]`, `23 → V[3]` (para no `4`, pois `21 < 4` é falso) | `V[2] = 21` | **`[-8, 4, 21, 23, 67]`** ✅ |

---

## 4. Vantagens e Complexidade do Insertion Sort (Slides 7, 8 e 9)

### As 5 Grandes Vantagens que Caem na Prova:
1. **Fácil implementação**: apenas dois laços `for` e uma variável `aux`.
2. **Mais eficiente na prática que os outros quadráticos**: supera tanto o **Bubble Sort** quanto o **Selection Sort**.
3. **Um dos mais rápidos para conjuntos pequenos de dados**: chega a **superar inclusive o Quick Sort** quando `N` é pequeno (e também vence o Quick Sort quando o vetor já está ordenado!).
4. **Estável**: não altera a ordem relativa de elementos com chaves iguais (pois o teste é estritamente `aux < V[j - 1]`, e **não** `<=`).
5. **Online (Tempo Real)**: pode ordenar elementos **à medida que os recebe**, sem precisar ter todo o conjunto de dados carregado na memória antes de iniciar a ordenação!

### Complexidade de Tempo (para `N` elementos):
- **Melhor caso — $O(N)$**: quando os elementos **já estão ordenados** (o laço interno falha imediatamente na primeira comparação, executando apenas `N - 1` comparações).
- **Pior caso — $O(N^2)$**: quando os elementos estão ordenados na **ordem inversa** (cada novo elemento desloca todos os anteriores).
- **Caso médio — $O(N^2)$**.
- **Memória extra**: **$O(1)$** (*in-place*, usa apenas `i, j, aux`).

### Pegadinha Clássica de Prova (Conexão com a Aula 8 — Quick Sort!)
> **Pergunta típica**: *"Em que situação o Insertion Sort é mais eficiente que o Quick Sort?"*  
> **Resposta exata dos Slides (Aula 7 Slide 7 + Aula 8 Slide 16)**:
> 1. Em **conjuntos pequenos de dados** (onde o custo de chamadas recursivas do Quick Sort pesa mais);
> 2. Quando o **array já está ordenado** (ou quase ordenado): o Quick Sort clássico sofre particionamento desbalanceado e cai para **$O(N^2)$**, enquanto o Insertion Sort brilha em **$O(N)$**!
