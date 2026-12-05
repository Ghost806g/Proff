# Módulo 2 — Alocação Dinâmica de Memória em C (`malloc`, `calloc`, `realloc`, `free` e `sizeof`)

*(Baseado no material de Estrutura de Dados I — Prof. Luiz Guilherme G. F. Spolador / MULTIVIX)*

## 1. O Dilema da Memória: Alocação Estática vs Alocação Dinâmica

Todo programa precisa de memória para armazenar suas variáveis. A questão central é: **quanto de memória reservar?**

### A) Alocação Estática ("O Mundo Predefinido")
O espaço de memória é definido **em tempo de compilação** (`int numero;`, `char nome_produto[50];`). Apesar de simples, traz **dois grandes problemas de rigidez** em aplicações reais:

1. **Desperdício de Recursos**: se você declara `char nome[100];` para guardar o nome `"Ana"`, você utiliza apenas **4 bytes** (`'A'`, `'n'`, `'a'`, `'\0'`) e **desperdiça 96 bytes**. Em grande escala, isso esgota memória à toa.
2. **Falta de Recursos e Perigo de *Buffer Overflow***: se você declara `char nome[10];` e o usuário digita `"Alexandre Magno"`, o programa tenta escrever além do espaço reservado, sobrescrevendo memória adjacente e causando travamentos (*Segmentation Fault*) ou falhas graves de segurança.

### B) Alocação Dinâmica ("Memória Sob Demanda")
A memória é solicitada e alocada no **Heap em tempo de execução**, enquanto o programa está rodando, usando funções da biblioteca **`<stdlib.h>`** e **ponteiros**:
- **Flexibilidade**: aloca exatamente o espaço necessário, quando necessário.
- **Eficiência**: evita desperdício de memória.
- **Adaptabilidade**: permite aumentar ou diminuir o bloco alocado durante a execução.

---

## 2. As Ferramentas Essenciais de `<stdlib.h>`

### 1) `sizeof()` — O Parceiro Indispensável de Portabilidade
O tamanho em bytes de um `int` ou de uma `struct` pode variar entre arquiteturas (ex.: 2 bytes em microcontroladores antigos vs 4 bytes em PCs modernos). Fixar números mágicos (*hardcoding*) é má prática. O operador `sizeof(tipo)` retorna o número exato de bytes na arquitetura atual.

### 2) `malloc()` — A Alocação Bruta (*Memory Allocation*)
- **O que faz**: reserva um bloco contíguo com a quantidade especificada de bytes (sem limpar os valores anteriores — contém *lixo de memória*).
- **O que retorna**: um ponteiro genérico **`void *`** apontando para o primeiro byte do bloco, ou **`NULL`** se não houver memória disponível.
- **Sintaxe geral com *cast* e `sizeof`**:
  ```c
  ponteiro = (cast_tipo *) malloc(quantidade * sizeof(cast_tipo));
  ```

#### Exemplo Prático (`malloc`): Alocar espaço para uma string de 30 caracteres

```c
#include <stdio.h>
#include <stdlib.h>

int main(void) {
    char *nome;

    // Aloca espaco para 30 caracteres.
    // sizeof(char) e sempre 1, mas e uma boa pratica usa-lo.
    nome = (char *) malloc(30 * sizeof(char));

    if (nome == NULL) {
        printf("Erro na alocacao de memoria!\n");
        return 1; // Encerra o programa com erro
    }

    printf("Digite um nome: ");
    fgets(nome, 30, stdin); // Le a string de forma segura

    printf("Nome digitado: %s\n", nome);

    free(nome); // Libera a memoria alocada!
    return 0;
}
```

---

### 3) `calloc()` — A Alocação Limpa
Similar à `malloc()`, mas com **duas diferenças cruciais**:
1. **Recebe dois argumentos separados**: `(quantidade_de_elementos, sizeof(cast_tipo))`.
2. **Inicializa todos os bytes do bloco alocado com `0`**, eliminando o "lixo de memória".

#### Exemplo Prático (`calloc`): Vetor com o quadrado dos `n` primeiros números

```c
#include <stdio.h>
#include <stdlib.h>

int main(void) {
    int *vetor, n, i;

    printf("Digite o numero de elementos (n): ");
    scanf("%d", &n);

    // Aloca memoria para 'n' inteiros e inicializa tudo com 0
    vetor = (int *) calloc(n, sizeof(int));

    if (vetor == NULL) {
        printf("Erro na alocacao!\n");
        return 1;
    }

    for (i = 0; i < n; i++) {
        vetor[i] = (i + 1) * (i + 1); // Calcula o quadrado
    }

    printf("Quadrados dos %d primeiros numeros:\n", n);
    for (i = 0; i < n; i++) {
        printf("%d ", vetor[i]);
    }
    printf("\n");

    free(vetor); // Libera a memoria
    return 0;
}
```

---

### 4) `free()` — A Liberação Obrigatória e Prevenção de *Memory Leak*
- **Regra de Ouro**: Para toda memória alocada dinamicamente (`malloc`, `calloc` ou `realloc`), **deve haver um `free(ponteiro)` correspondente**.
- Se você aloca memória e perde o ponteiro sem liberar (por exemplo, dentro de um laço ou ao sair de uma função), o bloco continua ocupado e inacessível — isso se chama **vazamento de memória (*memory leak*)**.

#### Exemplo Prático (`free`): Evitando um *Memory Leak* dentro de um loop

```c
#include <stdio.h>
#include <stdlib.h>

int *p; // Ponteiro global acessivel por ambas as funcoes

void aloca(void) {
    p = (int *) malloc(1000 * sizeof(int));
    if (p != NULL) {
        printf("Memoria alocada com sucesso!\n");
    } else {
        printf("Falha na alocacao!\n");
    }
}

void libera(void) {
    free(p);
    p = NULL;
    printf("Memoria liberada com sucesso!\n");
}

int main(void) {
    int i, n_vezes = 5;

    for (i = 0; i < n_vezes; i++) {
        printf("\nIteracao %d:\n", i + 1);
        aloca();
        // ... aqui o programa usaria a memoria ...
        libera(); // Se nao liberar a cada iteracao, vazam 5 blocos de 1000 ints!
    }
    return 0;
}
```

---

### 5) `realloc()` — Redimensionando a Memória Preservando os Dados
Se você alocou espaço para 10 notas ou 15 caracteres e agora precisa expandir para 30 sem perder os dados já gravados:
```c
novo_ponteiro = (cast_tipo *) realloc(ponteiro_antigo, novo_tamanho_em_bytes);
```
> **Importante**: A `realloc()` pode mover o bloco de memória para outro endereço caso não haja espaço contíguo livre para expandir no local atual. Por isso, sempre reatribua o ponteiro retornado!

#### Exemplo Prático (`realloc`): Aumentando o espaço de uma string dinamicamente

```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int main(void) {
    char *texto;

    // Aloca espaco inicial para 15 caracteres
    texto = (char *) malloc(15 * sizeof(char));
    if (texto == NULL) return 1;

    strcpy(texto, "Ola, mundo!");
    printf("Texto original: %s\n", texto);
    printf("Endereco original: %p\n", (void *)texto);

    // Realoca para um tamanho maior (30 caracteres) preservando "Ola, mundo!"
    char *novo_texto = (char *) realloc(texto, 30 * sizeof(char));
    if (novo_texto == NULL) {
        free(texto); // Se falhar, o bloco original ainda precisa ser liberado
        return 1;
    }
    texto = novo_texto;

    printf("\nMemoria realocada!\n");
    printf("Endereco novo: %p\n", (void *)texto);

    // Concatena mais texto ao espaco expandido
    strcat(texto, " Tudo bem?");
    printf("Texto final: %s\n", texto);

    free(texto); // Libera o bloco final
    return 0;
}
```

---

## 3. Quadro Comparativo Definitivo (`<stdlib.h>`) e Guia de Prova (Aula 6 — Parte 2)

| Função | Sintaxe Padrão | Inicializa com `0`? | Retorno em Sucesso / Falha | Quando Usar na Prova |
| :--- | :--- | :---: | :--- | :--- |
| **`malloc()`** | `(tipo *) malloc(n * sizeof(tipo))` | ❌ Não (lixo de memória) | `void *` / `NULL` | Alocação bruta rápida quando você já vai preencher todos os dados |
| **`calloc()`** | `(tipo *) calloc(n, sizeof(tipo))` | ✅ **Sim (zera todos os bytes)** | `void *` / `NULL` | Quando precisa de vetor limpo/zerado sem lixo de memória (2 argumentos!) |
| **`realloc()`** | `(tipo *) realloc(ptr, novo_tam_bytes)` | ❌ Novos bytes têm lixo | Novo `void *` / `NULL` | Expandir ou encolher bloco **preservando os dados originais** |
| **`free()`** | `free(ptr);` | — | `void` | **Obrigatório** para todo bloco alocado — devolve RAM e evita *Memory Leak* |

### Checklist de Ouro para Questões de Prova (Slide 37)
1. **Estática vs Dinâmica**: Estática = tamanho fixo em **tempo de compilação** (gera **desperdício** com `char nome[100]` guardando `"Ana"` → 4 bytes usados e 96 perdidos, ou **Buffer Overflow** com `char nome[10]` recebendo `"Alexandre Magno"`). Dinâmica = memória sob demanda em **tempo de execução** via `<stdlib.h>`.
2. **Por que usar `sizeof()`?**: Portabilidade entre arquiteturas (um `int` pode ter 2 ou 4 bytes dependendo da máquina); fixar números mágicos (*hardcoding*) é má prática.
3. **Por que fazer *cast* `(int *)` / `(char *)`?**: Porque `malloc`, `calloc` e `realloc` retornam ponteiro genérico **`void *`**.
4. **Verificação obrigatória de `NULL`**: sempre teste `if (ptr == NULL)` antes de usar o bloco — se faltar RAM, a função retorna `NULL`.
5. **Armadilha do `realloc()`**: se não houver espaço contíguo livre ao lado do bloco antigo, o `realloc()` **move o bloco para outro endereço** e copia os dados antigos; por isso você **deve sempre reatribuir o resultado ao ponteiro**.
6. **Regra de Ouro do `free()`**: se você chamar `malloc()` dentro de um `for` sem chamar `free()` antes da próxima alocação, perde a referência do bloco anterior e cria um **Vazamento de Memória (*Memory Leak*)**.


