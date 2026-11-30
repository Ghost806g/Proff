# Módulo 3 — Dados Estruturados em C: Matrizes, Triângulo de Pascal e Problemas Práticos

*(Baseado no material de Estrutura de Dados I — Prof. Luiz Guilherme G. F. Spolador / MULTIVIX)*

## 1. Definição e Organização de Matrizes em C

Uma **matriz** (ou *array bidimensional*) é uma estrutura de dados que organiza elementos **do mesmo tipo** e sob o **mesmo nome** em formato de tabela de 2 dimensões (**linhas $\times$ colunas**):

```c
tipo nome_da_matriz[linhas][colunas];
// Exemplo: 3 linhas, cada uma com 2 colunas (indices de 0 ate tamanho - 1)
int mat[3][2];
```

| | Coluna 0 | Coluna 1 |
|---|---|---|
| **Linha 0** | `mat[0][0]` | `mat[0][1]` |
| **Linha 1** | `mat[1][0]` | `mat[1][1]` |
| **Linha 2** | `mat[2][0]` | `mat[2][1]` |

### Como o C enxerga uma Matriz ("Vetor de Vetores")
Na declaração `int a[3][2] = { {1, 1}, {2, 2}, {3, 3} };` (que também pode ser escrita linearmente como `{1, 1, 2, 2, 3, 3}`):
- **`a`**: é um vetor com 3 elementos (onde cada elemento é um vetor de 2 inteiros).
- **`a[i]`**: é um vetor de 2 inteiros correspondente à $i$-ésima linha.
- **`a[i][j]`**: é o inteiro armazenado na linha `i`, coluna `j`.

---

## 2. Exemplo 1: Construindo e Imprimindo Matriz $3 \times 3$ (`a[i][j] = i + j + 1`)

```c
#include <stdio.h>

int main(void) {
    int i, j;
    int a[3][3];

    // Colocando valores em a: a[i][j] = i + j + 1
    for (i = 0; i < 3; i++) {
        for (j = 0; j < 3; j++) {
            a[i][j] = i + j + 1;
        }
    }

    // Mostrando os elementos da matriz em formato de tabela
    for (i = 0; i < 3; i++) {
        for (j = 0; j < 3; j++) {
            printf(" %d ", a[i][j]);
        }
        puts("");
    }
    return 0;
}
```

Saída gerada:
- Linha 0: `1  2  3`
- Linha 1: `2  3  4`
- Linha 2: `3  4  5`

---

## 3. Exemplo 2: Triângulo de Pascal em C com Matriz

No **Triângulo de Pascal**, a primeira coluna de cada linha vale `1`, os elementos acima da diagonal principal valem `0`, e cada elemento interno é a soma dos dois elementos acima dele na linha anterior:

$$a[i][j] = a[i - 1][j - 1] + a[i - 1][j]$$

### Os 3 Passos do Algoritmo:
1. **Passo 1**: Construir uma matriz $n \times n$ inicializada com zeros.
2. **Passo 2**: Preencher a primeira coluna (`j == 0`) com `1`.
3. **Passo 3**: Calcular os demais elementos para `i = 1..n-1` e `j = 1..i` usando `a[i][j] = a[i-1][j-1] + a[i-1][j]`.

```c
#include <stdio.h>

#define N 7

int main(void) {
    int i, j, a[N][N];

    // Passos 1 e 2: Inicializa coluna 0 com 1 e o restante com 0
    for (i = 0; i < N; i++) {
        for (j = 0; j < N; j++) {
            if (j == 0)
                a[i][j] = 1;
            else
                a[i][j] = 0;
        }
    }

    // Passo 3: Calcula os demais elementos do Triangulo de Pascal
    for (i = 1; i < N; i++) {
        for (j = 1; j <= i; j++) {
            a[i][j] = a[i - 1][j - 1] + a[i - 1][j];
        }
    }

    // Imprime o Triangulo de Pascal
    for (i = 0; i < N; i++) {
        for (j = 0; j <= i; j++) {
            printf("%4d", a[i][j]);
        }
        printf("\n");
    }
    return 0;
}
```

---

## 4. Exemplo 3: Média Ponderada de Notas Bimestrais (Multiplicação Matriz $\times$ Vetor)

**Problema dos Slides**: As 4 notas bimestrais de uma turma de `M` alunos estão em uma matriz `notas[M][4]`. Sabendo que os bimestres 1, 2, 3 e 4 possuem pesos `{1, 2, 1, 2}` (soma dos pesos = 6), calcular a média ponderada de cada aluno:

```c
#include <stdio.h>

#define ALUNOS 3
#define BIMESTRES 4

int main(void) {
    float notas[ALUNOS][BIMESTRES] = {
        {7.0f, 3.5f, 4.0f, 8.5f},
        {6.0f, 7.0f, 8.0f, 9.0f},
        {2.0f, 5.5f, 7.0f, 9.5f}
    };
    int pesos[BIMESTRES] = {1, 2, 1, 2};
    float medias[ALUNOS];
    int soma_pesos = 6;

    for (int i = 0; i < ALUNOS; i++) {
        float acumulador = 0.0f;
        for (int j = 0; j < BIMESTRES; j++) {
            acumulador += notas[i][j] * pesos[j];
        }
        medias[i] = acumulador / soma_pesos;
        printf("Aluno %d -> Media Ponderada = %.2f\n", i + 1, medias[i]);
    }
    return 0;
}
```

---

## 5. Exemplo 4: Produção de Grãos da Fazenda (3 Regiões $\times$ 4 Culturas)

**Problema dos Slides**: Uma fazenda dividida em 3 regiões registra em uma matriz `A[3][4]` a produção anual (em toneladas) de 4 culturas (0: Milho, 1: Soja, 2: Feijão, 3: Arroz). Calcular a produção por região, por cultura e o total da fazenda:

```c
#include <stdio.h>

#define REGIOES 3
#define CULTURAS 4

int main(void) {
    const char *nomes_culturas[CULTURAS] = {"Milho", "Soja", "Feijao", "Arroz"};
    float A[REGIOES][CULTURAS] = {
        {120.5f, 300.0f, 45.0f, 80.0f},
        {95.0f,  410.0f, 60.5f, 110.0f},
        {150.0f, 280.0f, 52.0f, 90.0f}
    };
    float total_fazenda = 0.0f;

    // (2) Producao de graos de cada regiao (soma das linhas)
    for (int r = 0; r < REGIOES; r++) {
        float soma_regiao = 0.0f;
        for (int c = 0; c < CULTURAS; c++) {
            soma_regiao += A[r][c];
        }
        total_fazenda += soma_regiao;
        printf("Regiao %d: %.1f toneladas\n", r + 1, soma_regiao);
    }

    // (3) Producao de graos de cada cultura (soma das colunas)
    for (int c = 0; c < CULTURAS; c++) {
        float soma_cultura = 0.0f;
        for (int r = 0; r < REGIOES; r++) {
            soma_cultura += A[r][c];
        }
        printf("Cultura %s: %.1f toneladas\n", nomes_culturas[c], soma_cultura);
    }

    // (4) Total geral da fazenda
    printf("Total produzido pela fazenda: %.1f toneladas\n", total_fazenda);
    return 0;
}
```

