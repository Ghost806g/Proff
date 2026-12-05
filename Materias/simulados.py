from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class QuestaoSimulado(BaseModel):
    """Questão de múltipla escolha de A a E (5 alternativas) com código e citação."""

    id: str
    numero: int
    tema: str
    dificuldade: str = "Média"
    enunciado: str
    codigo_c: str = ""
    alternativas: list[str] = Field(min_length=5, max_length=5)
    correta_indice: int = Field(ge=0, le=4)
    explicacao: str
    fonte: str


SIMULADO_ED1_C: list[QuestaoSimulado] = [
    QuestaoSimulado(
        id="ed1_q01",
        numero=1,
        tema="Ponteiros e Operadores (& e *)",
        dificuldade="Fácil",
        enunciado="Nos slides de Ponteiros em C (Prof. Luiz Guilherme / MULTIVIX), qual é o papel exato dos operadores `&` e `*` quando executamos o código abaixo e qual será o valor impresso ao final?",
        codigo_c=(
            "int idade = 25;\n"
            "int *ptr_idade = &idade;\n"
            "*ptr_idade = 30;\n"
            "printf(\"%d\", idade);"
        ),
        alternativas=[
            "`&` acessa o conteúdo e `*` retorna o endereço; imprime 25",
            "`&` retorna o endereço de memória de `idade` e `*ptr_idade = 30` modifica o valor guardado nesse endereço; imprime 30",
            "`*ptr_idade = 30` altera o endereço de memória para 0x0030; imprime 25",
            "`ptr_idade` cria uma cópia independente de `idade`; imprime 25",
            "O código não compila porque um ponteiro não pode apontar para uma variável local da `main`",
        ],
        correta_indice=1,
        explicacao="O operador `&idade` obtém o endereço de memória da variável `idade`. Já `*ptr_idade` (operador de indireção/desreferência) acessa e altera diretamente o valor armazenado naquele endereço, mudando `idade` de 25 para 30.",
        fonte="Slides Prof. Luiz Guilherme (MULTIVIX) — Ponteiros, pp. 2–6",
    ),
    QuestaoSimulado(
        id="ed1_q02",
        numero=2,
        tema="Tipagem e Aritmética de Ponteiros",
        dificuldade="Fácil",
        enunciado="Por que ponteiros em C possuem tipo (`int *`, `char *`, `double *`) se todos eles armazenam apenas um endereço de memória, e quantos bytes `ptr++` avança em cada caso (em arquitetura padrão de 32/64 bits)?",
        alternativas=[
            "O tipo é apenas decorativo; `ptr++` sempre soma 1 byte ao endereço independentemente do tipo",
            "O tipo informa ao compilador quantos bytes o dado original ocupa: `char *` avança 1 byte, `int *` avança 4 bytes e `double *` avança 8 bytes",
            "O tipo serve para permitir multiplicar dois ponteiros (`p1 * p2`) com segurança",
            "`char *` avança 4 bytes, `int *` avança 2 bytes e `double *` avança 16 bytes",
            "`ptr++` não altera o endereço; ele apenas soma 1 ao valor apontado",
        ],
        correta_indice=1,
        explicacao="Conforme os slides 5 e 7 de Ponteiros: o tipo informa ao compilador quantos bytes o dado original ocupa na memória. Por isso, `ptr++` ou `ptr + 1` avança para o próximo elemento do tipo (`sizeof(tipo)`): 1 byte em `char *`, 4 bytes em `int *` e 8 bytes em `double *`.",
        fonte="Slides Prof. Luiz Guilherme (MULTIVIX) — Ponteiros, pp. 5, 7–8",
    ),
    QuestaoSimulado(
        id="ed1_q03",
        numero=3,
        tema="Operações Válidas e Inválidas com Ponteiros",
        dificuldade="Média",
        enunciado="Dados dois ponteiros `int *p1` e `int *p2` que apontam para elementos de um vetor em C, qual das operações abaixo é INVÁLIDA e proibida pelo compilador C?",
        alternativas=[
            "Atribuição: `p1 = p2;`",
            "Incremento: `p1++;`",
            "Deslocamento inteiro: `*(p1 + 2)`",
            "Comparação relacional: `if (p1 == p2)` ou `if (p1 < p2)`",
            "Multiplicação ou soma de dois ponteiros: `p1 * p2` ou `p1 + p2`",
        ],
        correta_indice=4,
        explicacao="Segundo o slide 8 de Ponteiros ('Operações Inválidas'): não é possível multiplicar, dividir ou somar dois ponteiros entre si (`p1 + p2`, `p1 * p2`, `p1 / p2`). Atribuição, soma/subtração com inteiro e comparações (`==`, `!=`, `>`, `<`) são válidas.",
        fonte="Slides Prof. Luiz Guilherme (MULTIVIX) — Ponteiros, pp. 7–8",
    ),
    QuestaoSimulado(
        id="ed1_q04",
        numero=4,
        tema="Ponteiros para Structs (->) e Dupla Indireção (**)",
        dificuldade="Média",
        enunciado="Analise o código em C abaixo envolvendo `struct Aluno` e níveis de indireção (`int **pp_x`). Quais são, respectivamente, a forma equivalente a `ptr_aluno->matricula` e o valor impresso por `**pp_x`?",
        codigo_c=(
            "struct Aluno { char nome[50]; int matricula; };\n"
            "struct Aluno joao = {\"Joao da Silva\", 12345};\n"
            "struct Aluno *ptr_aluno = &joao;\n\n"
            "int x = 100;\n"
            "int *p_x = &x;\n"
            "int **pp_x = &p_x;"
        ),
        alternativas=[
            "`*ptr_aluno.matricula` e `0`",
            "`(*ptr_aluno).matricula` e `100`",
            "`&ptr_aluno.matricula` e o endereço de `p_x`",
            "`ptr_aluno.matricula` e `12345`",
            "`(**ptr_aluno).matricula` e `200`",
        ],
        correta_indice=1,
        explicacao="Nos slides 13–16 de Ponteiros: o operador seta `ptr_aluno->matricula` é um atalho exato para `(*ptr_aluno).matricula` (os parênteses são obrigatórios porque `.` tem precedência maior que `*`). E `**pp_x` faz a dupla desreferência (`*(*pp_x)` -> `*p_x` -> `x`), resultando em `100`.",
        fonte="Slides Prof. Luiz Guilherme (MULTIVIX) — Ponteiros, pp. 13–16",
    ),
    QuestaoSimulado(
        id="ed1_q05",
        numero=5,
        tema="Passagem por Referência (Função Swap) e Matrizes com Ponteiro",
        dificuldade="Média",
        enunciado="Nos slides 11, 12, 17 e 18 de Ponteiros, vemos `swap_errado(int a, int b)` vs `swap_correto(int *ptr_a, int *ptr_b)` e o zeramento de uma matriz `int matriz[50][50]`. Assinale a alternativa CORRETA:",
        codigo_c=(
            "void swap_correto(int *ptr_a, int *ptr_b) {\n"
            "    int temp = *ptr_a;\n"
            "    *ptr_a = *ptr_b;\n"
            "    *ptr_b = temp;\n"
            "}"
        ),
        alternativas=[
            "`swap_errado(n1, n2)` troca os valores originais na `main`, pois C usa passagem por referência como padrão",
            "Para `swap_correto` funcionar na `main`, devemos passar os endereços `swap_correto(&n1, &n2);`, e uma matriz 50x50 pode ser zerada com um único laço `for` usando `int *ptr = &matriz[0][0];` porque ocupa um bloco contínuo de 2500 inteiros na memória",
            "Uma matriz 50x50 em C não é contígua na memória, exigindo obrigatoriamente `malloc` para cada célula",
            "`swap_correto` deve ser chamada como `swap_correto(*n1, *n2)`",
            "Não é possível modificar variáveis da `main` dentro de outra função em C",
        ],
        correta_indice=1,
        explicacao="Por padrão, C usa passagem por valor (cria cópias locais). Para alterar `n1` e `n2` da `main`, passamos seus endereços `&n1` e `&n2` para `swap_correto(int *ptr_a, int *ptr_b)`. Além disso, como uma matriz em C é um bloco contínuo de memória, um ponteiro `int *ptr = &matriz[0][0]` percorre os 2500 elementos linearmente com `*ptr = 0; ptr++;`.",
        fonte="Slides Prof. Luiz Guilherme (MULTIVIX) — Ponteiros, pp. 11–12, 17–18",
    ),
    QuestaoSimulado(
        id="ed1_q06",
        numero=6,
        tema="Alocação Estática vs Dinâmica e Buffer Overflow",
        dificuldade="Fácil",
        enunciado="De acordo com os slides 20 a 24 ('O Dilema da Memória' e 'Os Problemas da Rigidez'), quais são os dois grandes problemas da alocação estática em C (ex.: `char nome[100];` ou `char nome[10];`)?",
        alternativas=[
            "Lentidão do processador e impossibilidade de usar `printf`",
            "Desperdício de recursos (ex.: gravar `'Ana\\0'` = 4 bytes em `char nome[100]` desperdiça 96 bytes) e Falta de recursos / Perigo de Buffer Overflow (gravar `'Alexandre Magno'` em `char nome[10]` invade memória vizinha)",
            "Obrigatoriedade de chamar `free()` para variáveis estáticas como `int numero;`",
            "Variáveis estáticas são sempre inicializadas com `NULL` e causam erro de compilação",
            "A alocação estática só permite armazenar números inteiros e proíbe vetores de `char`",
        ],
        correta_indice=1,
        explicacao="Nos slides 22 e 23: a rigidez da alocação estática (definida em tempo de compilação) gera (1) Desperdício de Recursos quando o vetor é muito maior que o dado real ('Ana' usa 4 bytes de 100) e (2) Perigo de Buffer Overflow quando o dado excede o tamanho fixo ('Alexandre Magno' em `char nome[10]`).",
        fonte="Slides Prof. Luiz Guilherme (MULTIVIX) — Alocação Dinâmica, pp. 20–24",
    ),
    QuestaoSimulado(
        id="ed1_q07",
        numero=7,
        tema="Alocação Dinâmica: malloc() e sizeof()",
        dificuldade="Média",
        enunciado="Sobre `malloc()` e `sizeof()` da biblioteca `<stdlib.h>` (slides 25 a 28), analise o trecho abaixo e assinale a afirmativa CORRETA:",
        codigo_c=(
            "char *nome;\n"
            "nome = (char *) malloc(30 * sizeof(char));\n"
            "if (nome == NULL) {\n"
            "    printf(\"Erro na alocacao de memoria!\\n\");\n"
            "    return 1;\n"
            "}"
        ),
        alternativas=[
            "`malloc()` inicializa automaticamente todos os 30 bytes com zero (`'\\0'`)",
            "`malloc()` retorna um ponteiro genérico `void *` (por isso fazemos o cast `(char *)`), usa `sizeof()` para garantir portabilidade entre arquiteturas e retorna `NULL` se não houver memória disponível",
            "`sizeof(int)` vale obrigatoriamente 8 bytes em qualquer computador ou microcontrolador já fabricado",
            "Se `malloc()` falhar, o programa encerra sozinho sem retornar `NULL`",
            "Não é necessário chamar `free(nome)` ao final porque `malloc()` aloca na Stack",
        ],
        correta_indice=1,
        explicacao="Conforme os slides 25–28: `malloc()` faz a alocação bruta em bytes, retorna `void *` (exigindo cast como `(char *)` ou `(int *)`), retorna `NULL` caso falhe, e deve sempre ser combinada com `sizeof(tipo)` porque o tamanho de tipos como `int` ou `struct` pode variar entre arquiteturas.",
        fonte="Slides Prof. Luiz Guilherme (MULTIVIX) — Alocação Dinâmica, pp. 25–28",
    ),
    QuestaoSimulado(
        id="ed1_q08",
        numero=8,
        tema="calloc() vs malloc() e Vazamento de Memória (free)",
        dificuldade="Média",
        enunciado="Nos slides 29 a 33 de Alocação Dinâmica, estudamos `calloc()` ('A Alocação Limpa') e `free()` ('A Liberação Obrigatória'). Qual alternativa descreve corretamente o funcionamento dessas funções?",
        codigo_c=(
            "vetor = (int *) calloc(n, sizeof(int));\n"
            "// ... uso do vetor ...\n"
            "free(vetor);"
        ),
        alternativas=[
            "`calloc()` recebe apenas 1 argumento em bytes e deixa lixo de memória no bloco alocado",
            "`calloc(n, sizeof(int))` recebe dois argumentos (quantidade e tamanho de cada elemento), inicializa todos os bytes com 0 para evitar lixo de memória, e `free(vetor)` libera o bloco evitando vazamento de memória (memory leak)",
            "Se alocarmos memória dentro de um loop `for` de 5 iterações sem chamar `free()`, o C libera os blocos anteriores automaticamente",
            "`free(vetor)` apaga o código-fonte do programa no disco rígido",
            "`calloc()` só pode ser usada para alocar matrizes tridimensionais",
        ],
        correta_indice=1,
        explicacao="Nos slides 29–33: `calloc(quantidade, sizeof(tipo))` recebe 2 argumentos e zera todos os bytes do bloco alocado (evitando lixo de memória). E a Regra de Ouro do `free()`: para todo `malloc`, `calloc` ou `realloc`, deve haver um `free()` correspondente para evitar memory leaks.",
        fonte="Slides Prof. Luiz Guilherme (MULTIVIX) — Alocação Dinâmica, pp. 29–33",
    ),
    QuestaoSimulado(
        id="ed1_q09",
        numero=9,
        tema="Redimensionamento com realloc()",
        dificuldade="Média",
        enunciado="No exemplo do slide 36, uma string alocada inicialmente com 15 `char` (`\"Ola, mundo!\"`) precisa ser expandida para 30 `char` para concatenar `\" Tudo bem?\"`. Por que é fundamental reatribuir o ponteiro ao chamar `realloc()`?",
        codigo_c=(
            "texto = (char *) malloc(15 * sizeof(char));\n"
            "strcpy(texto, \"Ola, mundo!\");\n"
            "texto = (char *) realloc(texto, 30 * sizeof(char));"
        ),
        alternativas=[
            "Porque a `realloc()` apaga todo o texto original `\"Ola, mundo!\"` e preenche com números aleatórios",
            "Porque a `realloc()` preserva o conteúdo original, mas pode mover o bloco de memória para um novo endereço caso não haja espaço contíguo suficiente para expandir no local antigo",
            "Porque a `realloc()` sempre duplica o endereço anterior multiplicando por 2",
            "Porque a `realloc()` só funciona se o primeiro argumento for `NULL`",
            "Porque após `realloc()` não é mais permitido chamar `free(texto)`",
        ],
        correta_indice=1,
        explicacao="Conforme destacado em amarelo no slide 35: `realloc()` redimensiona o bloco preservando o conteúdo original, mas pode mover o bloco para outro lugar na memória se não houver espaço contíguo para crescer onde estava. Por isso devemos sempre atualizar o ponteiro com o endereço retornado.",
        fonte="Slides Prof. Luiz Guilherme (MULTIVIX) — Alocação Dinâmica, pp. 34–37",
    ),
    QuestaoSimulado(
        id="ed1_q10",
        numero=10,
        tema="Matrizes em C: Triângulo de Pascal",
        dificuldade="Média",
        enunciado="Na construção do Triângulo de Pascal em uma matriz `a[n][n]` em C, após preencher a coluna 0 com `1` (`a[i][0] = 1`) e o restante com `0`, qual fórmula preenche cada elemento interno no laço abaixo?",
        codigo_c=(
            "for (i = 1; i < n; i++)\n"
            "    for (j = 1; j <= i; j++)\n"
            "        a[i][j] = /* FORMULA AQUI */;"
        ),
        alternativas=[
            "`a[i - 1][j - 1] + a[i - 1][j]`",
            "`a[i][j - 1] + a[i][j + 1]`",
            "`i + j + 1`",
            "`a[i - 1][j] * a[i][j - 1]`",
            "`a[i - 1][0] + j`",
        ],
        correta_indice=0,
        explicacao="No Triângulo de Pascal, cada elemento `a[i][j]` é a soma do elemento da linha anterior e coluna anterior (`a[i-1][j-1]`) com o elemento imediatamente acima (`a[i-1][j]`): `a[i][j] = a[i - 1][j - 1] + a[i - 1][j]`.",
        fonte="Prof. Luiz Guilherme (MULTIVIX) — Dados Estruturados: Matrizes",
    ),
    QuestaoSimulado(
        id="ed1_q11",
        numero=11,
        tema="Recursividade e Busca Binária em C",
        dificuldade="Média",
        enunciado="Na função `busca_binaria_rec(const int *V, int inicio, int fim, int alvo)` aplicada ao vetor ordenado `int V[7] = {-8, 4, 21, 23, 54, 67, 90};` com `inicio = 0`, `fim = 6` e `alvo = 21`, quais índices `meio` são testados até encontrar o valor `21`?",
        codigo_c=(
            "int meio = (inicio + fim) / 2;\n"
            "if (V[meio] == alvo) return meio;\n"
            "if (alvo < V[meio]) return busca_binaria_rec(V, inicio, meio - 1, alvo);\n"
            "return busca_binaria_rec(V, meio + 1, fim, alvo);"
        ),
        alternativas=[
            "Testa `meio = 0`, `meio = 1` e `meio = 2` sequencialmente",
            "1ª chamada: `meio = 3` (`V[3] = 23`); como `21 < 23`, chama para `[0..2]`; 2ª chamada: `meio = 1` (`V[1] = 4`); como `21 > 4`, chama para `[2..2]`; 3ª chamada: `meio = 2` (`V[2] = 21`, achou!)",
            "Encontra na 1ª chamada porque `meio = 2`",
            "Testa `meio = 6`, `meio = 5` e `meio = 2`",
            "Retorna `-1` porque o vetor possui um número negativo (`-8`)",
        ],
        correta_indice=1,
        explicacao="Em `[0..6]`, `meio = (0+6)/2 = 3` (`V[3]=23`). Como `21 < 23`, busca à esquerda `[0..2]`, onde `meio = (0+2)/2 = 1` (`V[1]=4`). Como `21 > 4`, busca à direita `[2..2]`, onde `meio = (2+2)/2 = 2` (`V[2]=21`), encontrando em 3 passos (O(log N)).",
        fonte="Estruturas de Dados I — Recursividade e Busca Binária em C",
    ),
    QuestaoSimulado(
        id="ed1_q12",
        numero=12,
        tema="Conceitos de Ordenação: Estabilidade e Ordenação Interna vs Externa",
        dificuldade="Fácil",
        enunciado="Considerando a entrada não ordenada `5a, 2, 5b, 3, 4, 1` (onde `5a` e `5b` possuem a mesma chave numérica `5`), o que caracteriza uma ordenação **INTERNA** e **ESTÁVEL** em Estruturas de Dados?",
        alternativas=[
            "Os dados ficam em arquivo no disco rígido e o resultado final é `1, 2, 3, 4, 5b, 5a`",
            "O conjunto de dados cabe todo na memória principal (RAM) e a ordem relativa de chaves iguais é preservada, resultando em `1, 2, 3, 4, 5a, 5b`",
            "O algoritmo nunca realiza trocas de elementos e só ordena strings em ordem decrescente",
            "A ordenação descarta elementos duplicados, resultando em `1, 2, 3, 4, 5a`",
            "A ordenação exige obrigatoriamente complexidade O(1)",
        ],
        correta_indice=1,
        explicacao="Na Ordenação Interna todo o conjunto cabe na memória RAM (qualquer elemento é acessado imediatamente); na Externa os dados não cabem na RAM e ficam em arquivo. Um algoritmo é Estável quando preserva a ordem relativa original de chaves iguais (`5a` permanece antes de `5b`: `1, 2, 3, 4, 5a, 5b`).",
        fonte="Prof. Luiz Guilherme (MULTIVIX) — Aula 5: Ordenação",
    ),
    QuestaoSimulado(
        id="ed1_q13",
        numero=13,
        tema="Algoritmo Bubble Sort em C (Passo a Passo)",
        dificuldade="Média",
        enunciado="Aplicando a implementação abaixo de `bubbleSort(V, 5)` ao vetor inicial `[23, 4, 67, -8, 21]`, qual é o estado exato do vetor imediatamente ao final da **1ª iteração completa** do laço `do-while`?",
        codigo_c=(
            "do {\n"
            "    continua = 0;\n"
            "    for (i = 0; i < fim - 1; i++) {\n"
            "        if (V[i] > V[i+1]) {\n"
            "            aux = V[i]; V[i] = V[i+1]; V[i+1] = aux;\n"
            "            continua = i;\n"
            "        }\n"
            "    }\n"
            "    fim--;\n"
            "} while (continua != 0);"
        ),
        alternativas=[
            "`[-8, 4, 21, 23, 67]` (o Bubble Sort ordena tudo em uma única passada)",
            "`[4, 23, -8, 21, 67]` (o maior valor `67` borbulha até a última posição)",
            "`[-8, 4, 67, 23, 21]` (apenas o menor valor `-8` vai para a posição 0)",
            "`[4, -8, 21, 23, 67]` (estado da 2ª iteração)",
            "`[23, 4, -8, 21, 67]` (não compara `23` e `4`)",
        ],
        correta_indice=1,
        explicacao="Na 1ª iteração do `do-while` (`fim = 5`): `i=0` troca 23 e 4 -> `[4, 23, 67, -8, 21]`; `i=1` mantém 23 e 67; `i=2` troca 67 e -8 -> `[4, 23, -8, 67, 21]`; `i=3` troca 67 e 21 -> Final da 1ª iteração: `[4, 23, -8, 21, 67]` com `67` fixado na última posição.",
        fonte="Prof. Luiz Guilherme (MULTIVIX) — Aula 5: Bubble Sort",
    ),
    QuestaoSimulado(
        id="ed1_q14",
        numero=14,
        tema="Algoritmo Selection Sort em C (Passo a Passo e Complexidade)",
        dificuldade="Média",
        enunciado="Aplicando `selectionSort(V, 5)` ao vetor inicial `[23, 4, 67, -8, 21]`, qual é o estado do vetor após a **1ª troca (`i = 0`)** e qual é a complexidade de tempo do Selection Sort?",
        codigo_c=(
            "for (i = 0; i < N - 1; i++) {\n"
            "    menor = i;\n"
            "    for (j = i + 1; j < N; j++)\n"
            "        if (V[j] < V[menor]) menor = j;\n"
            "    if (i != menor) {\n"
            "        troca = V[i]; V[i] = V[menor]; V[menor] = troca;\n"
            "    }\n"
            "}"
        ),
        alternativas=[
            "Após `i=0`: `[4, 23, 67, -8, 21]` | Complexidade: O(N) no melhor caso",
            "Após `i=0`: `[-8, 4, 67, 23, 21]` (troca `V[0]=23` com o menor `V[3]=-8`) | Complexidade: sempre O(N^2) em todos os casos, mas supera o Bubble Sort na prática",
            "Após `i=0`: `[23, 4, 21, -8, 67]` | Complexidade: O(N log N)",
            "Após `i=0`: `[-8, 23, 4, 67, 21]` | Complexidade: O(1)",
            "Após `i=0`: `[-8, 4, 21, 23, 67]` | Complexidade: O(N) no pior caso",
        ],
        correta_indice=1,
        explicacao="Em `i = 0`, o Selection Sort procura o menor elemento no restante do array, encontra `-8` no índice `3` e troca `V[0]` com `V[3]`, gerando `[-8, 4, 67, 23, 21]`. Sua complexidade é sempre O(N^2) (independe da ordem inicial), não requer memória adicional e supera o Bubble Sort na prática.",
        fonte="Prof. Luiz Guilherme (MULTIVIX) — Aula 5: Selection Sort",
    ),
    QuestaoSimulado(
        id="ed1_q15",
        numero=15,
        tema="Algoritmo Insertion Sort em C (Funcionamento, Estabilidade e Online)",
        dificuldade="Média",
        enunciado="Analise a implementação em C do `insertionSort(V, N)` abaixo. Por que o Insertion Sort é considerado superior à maioria dos algoritmos quadráticos e chega a vencer o Quick Sort em situações específicas?",
        codigo_c=(
            "void insertionSort(int *V, int N) {\n"
            "    int i, j, aux;\n"
            "    for (i = 1; i < N; i++) {\n"
            "        aux = V[i];\n"
            "        for (j = i; (j > 0) && (aux < V[j - 1]); j--)\n"
            "            V[j] = V[j - 1];\n"
            "        V[j] = aux;\n"
            "    }\n"
            "}"
        ),
        alternativas=[
            "Porque ele divide o vetor ao meio recursivamente com `malloc()` em O(log N)",
            "Porque é estável, online (ordena elementos em tempo real à medida que os recebe), atinge O(N) no melhor caso (já ordenado) e é um dos mais rápidos para conjuntos pequenos, superando inclusive o Quick Sort",
            "Porque seu pior caso é O(N) quando o vetor está em ordem inversa",
            "Porque não utiliza nenhum laço de repetição",
            "Porque altera a ordem de chaves iguais para economizar memória",
        ],
        correta_indice=1,
        explicacao="O Insertion Sort desloca elementos maiores para a frente (`V[j] = V[j - 1]`) e insere `aux` na posição vaga. Ele é Estável, Online (pode ordenar elementos à medida que chegam sem ter todo o conjunto), atinge O(N) quando já ordenado (enquanto o Quick Sort cai para O(N^2)!) e supera até o Quick Sort em conjuntos pequenos.",
        fonte="Prof. Luiz Guilherme (MULTIVIX) — Aula 7: Insertion Sort",
    ),
    QuestaoSimulado(
        id="ed1_q16",
        numero=16,
        tema="Algoritmo Merge Sort em C (Funções mergeSort e merge com malloc/free)",
        dificuldade="Difícil",
        enunciado="Na função `merge(int *V, int inicio, int meio, int fim)` em C abaixo, qual é a finalidade exata das variáveis de controle `fim1` e `fim2` e por que `free(temp)` é obrigatório ao final da função?",
        codigo_c=(
            "if (!fim1 && !fim2) {\n"
            "    if (V[p1] < V[p2]) temp[i] = V[p1++];\n"
            "    else              temp[i] = V[p2++];\n"
            "    if (p1 > meio) fim1 = 1;\n"
            "    if (p2 > fim)  fim2 = 1;\n"
            "} else {\n"
            "    if (!fim1) temp[i] = V[p1++];\n"
            "    else       temp[i] = V[p2++];\n"
            "}"
        ),
        alternativas=[
            "`fim1` e `fim2` indicam erro de alocação de memória e `free(temp)` apaga o vetor original `V`",
            "`fim1` e `fim2` sinalizam quando a 1ª metade (`p1 > meio`) ou a 2ª metade (`p2 > fim`) terminou, permitindo copiar o restante da outra metade para `temp`; após copiar `temp` de volta para `V`, `free(temp)` libera a memória auxiliar evitando memory leak",
            "`fim1` e `fim2` interrompem o programa na primeira comparação para garantir complexidade O(1)",
            "`temp` é alocado na Stack e `free(temp)` é opcional",
            "O código ordena apenas os dois primeiros elementos do array `V`",
        ],
        correta_indice=1,
        explicacao="Enquanto `!fim1 && !fim2`, intercalamos escolhendo o menor entre `V[p1]` e `V[p2]`. Quando `p1 > meio` (`fim1 = 1`) ou `p2 > fim` (`fim2 = 1`), um subvetor terminou e o bloco `else` copia o restante do outro subvetor. Por fim, copiamos `temp` de volta para `V` e chamamos `free(temp)` para evitar vazamento de memória.",
        fonte="Prof. Luiz Guilherme (MULTIVIX) — Aula 7: Merge Sort",
    ),
    QuestaoSimulado(
        id="ed1_q17",
        numero=17,
        tema="Merge Sort: Complexidade O(N log N) e Comparações vs Quick Sort",
        dificuldade="Difícil",
        enunciado="Sobre a complexidade de tempo, estabilidade e consumo de memória do **Merge Sort**, assinale a alternativa CORRETA:",
        codigo_c=(
            "void mergeSort(int *V, int inicio, int fim) {\n"
            "    int meio;\n"
            "    if (inicio < fim) {\n"
            "        meio = (inicio + fim) / 2;\n"
            "        mergeSort(V, inicio, meio);\n"
            "        mergeSort(V, meio + 1, fim);\n"
            "        merge(V, inicio, meio, fim);\n"
            "    }\n"
            "}"
        ),
        alternativas=[
            "Tem complexidade O(N log N) em TODOS os casos (melhor, médio e pior), sua eficiência não depende da ordem inicial, é estável, realiza no pior caso cerca de 39% menos comparações que o Quick Sort no caso médio, mas possui gasto extra de memória para o array auxiliar `temp`",
            "Degrada para O(N^2) quando o vetor já está ordenado e não utiliza memória extra",
            "É mais lento que o Selection Sort para vetores grandes",
            "Não é estável porque aloca o array `temp` com `malloc`",
            "Executa em O(N) no pior caso sem precisar de recursão",
        ],
        correta_indice=0,
        explicacao="O Merge Sort garante O(N log N) em todos os casos (independe da ordem inicial), é Estável, realiza no pior caso ~39% menos comparações que o Quick Sort no caso médio (e no melhor caso cerca de metade das iterações do seu pior caso), tendo como principal desvantagem o gasto extra de memória O(N) do vetor auxiliar `temp`.",
        fonte="Prof. Luiz Guilherme (MULTIVIX) — Aula 7: Merge Sort",
    ),
    QuestaoSimulado(
        id="ed1_q18",
        numero=18,
        tema="Quick Sort (Aula 8): Rastreio Passo a Passo da Função particiona()",
        dificuldade="Difícil",
        enunciado="Analise a implementação em C da função `particiona(int *V, int inicio, int final)` abaixo. Aplicando `particiona(V, 0, 6)` ao vetor inicial `V = [23, 4, 67, -8, 90, 54, 21]` (com `pivo = V[0] = 23`), qual será o **estado exato do vetor `V`** e o **índice retornado (`dir`)** ao término dessa primeira chamada?",
        codigo_c=(
            "int particiona(int *V, int inicio, int final) {\n"
            "    int esq = inicio, dir = final, pivo = V[inicio], aux;\n"
            "    while (esq < dir) {\n"
            "        while (esq <= final && V[esq] <= pivo) esq++;\n"
            "        while (dir >= 0 && V[dir] > pivo) dir--;\n"
            "        if (esq < dir) {\n"
            "            aux = V[esq]; V[esq] = V[dir]; V[dir] = aux;\n"
            "        }\n"
            "    }\n"
            "    V[inicio] = V[dir];\n"
            "    V[dir] = pivo;\n"
            "    return dir;\n"
            "}"
        ),
        alternativas=[
            "`[-8, 4, 21, 23, 90, 54, 67]` e retorna `dir = 3` (pivô `23` fixado definitivamente no índice 3)",
            "`[-8, 4, 21, 23, 54, 67, 90]` e retorna `dir = 3` (já ordena também a metade direita na 1ª chamada)",
            "`[4, 21, -8, 23, 67, 90, 54]` e retorna `dir = 2`",
            "`[21, 4, 67, -8, 90, 54, 23]` e retorna `dir = 6`",
            "`[23, 4, 21, -8, 90, 54, 67]` e retorna `dir = 0` (sem mover o pivô ao final)",
        ],
        correta_indice=0,
        explicacao="Rastreando `particiona(V, 0, 6)` com `pivo = 23`: (1) Na 1ª passada do `while(esq < dir)`, `esq` avança por `23` e `4` e para em `V[2] = 67`; `dir` já para em `V[6] = 21`; como `2 < 6`, troca `67` e `21` -> `[23, 4, 21, -8, 90, 54, 67]`. (2) Na 2ª passada, `esq` avança por `21` e `-8` e para em `V[4] = 90`; `dir` recua por `67`, `54`, `90` e para em `V[3] = -8`. Como `dir(3) < esq(4)`, o `while` encerra! (3) Por fim, `V[0] = V[3]` (`-8`) e `V[3] = 23` (pivô), gerando `[-8, 4, 21, 23, 90, 54, 67]` e retornando `dir = 3`!",
        fonte="Prof. Luiz Guilherme (MULTIVIX) — Aula 8: Quick Sort",
    ),
    QuestaoSimulado(
        id="ed1_q19",
        numero=19,
        tema="Quick Sort (Aula 8): Pior Caso O(N^2), Particionamento Desbalanceado e Estabilidade",
        dificuldade="Difícil",
        enunciado="No Quick Sort clássico (`pivo = V[inicio]`, dividindo recursivamente em `[inicio .. pivo-1]` e `[pivo+1 .. fim]`), quando ocorre o seu **pior caso de complexidade $O(N^2)$**, qual algoritmo o supera nesse cenário e o Quick Sort é estável?",
        codigo_c=(
            "void quickSort(int *V, int inicio, int fim) {\n"
            "    int pivo;\n"
            "    if (fim > inicio) {\n"
            "        pivo = particiona(V, inicio, fim);\n"
            "        quickSort(V, inicio, pivo - 1);\n"
            "        quickSort(V, pivo + 1, fim);\n"
            "    }\n"
            "}"
        ),
        alternativas=[
            "O pior caso $O(N^2)$ ocorre no particionamento não balanceado (partições de tamanho `N-1` e `0` a cada nível), situação que acontece quando o array **já está ordenado** — nesse caso o **Insertion Sort ($O(N)$)** é mais eficiente; além disso, o Quick Sort **NÃO é estável**",
            "O pior caso $O(N^2)$ ocorre apenas quando o vetor está completamente aleatório, e o Quick Sort é sempre estável",
            "O Quick Sort nunca atinge $O(N^2)$; sua complexidade é sempre $O(N \\log N)$ em todos os casos, inclusive quando o vetor já está ordenado",
            "No vetor já ordenado, o Quick Sort executa em $O(1)$ e supera o Insertion Sort",
            "O Quick Sort precisa alocar um array auxiliar de tamanho `N` com `malloc()` a cada chamada recursiva",
        ],
        correta_indice=0,
        explicacao="Quando o particionamento não é balanceado, o pivô separa o array de `N` em uma partição com `N - 1` elementos e outra com `0` elementos em cada nível recursivo, levando o tempo para O(N^2). Com `pivo = V[inicio]`, isso ocorre exatamente quando o vetor já está ordenado (cenário em que o Insertion Sort executa em O(N)!). Além disso, o Quick Sort NÃO é estável, embora seja a melhor opção prática para grandes conjuntos desordenados.",
        fonte="Prof. Luiz Guilherme (MULTIVIX) — Aula 8: Quick Sort",
    ),
    QuestaoSimulado(
        id="ed1_q20",
        numero=20,
        tema="Comparativo Final dos 5 Algoritmos de Ordenação (Aulas 5, 7 e 8)",
        dificuldade="Difícil",
        enunciado="Comparando os 5 algoritmos de ordenação estudados em C (**Bubble Sort, Selection Sort, Insertion Sort, Merge Sort e Quick Sort**), assinale a alternativa em que TODAS as afirmações são verdadeiras:",
        codigo_c=(
            "// Resumo de Assinaturas em C:\n"
            "void bubbleSort(int *V, int N);\n"
            "void selectionSort(int *V, int N);\n"
            "void insertionSort(int *V, int N);\n"
            "void mergeSort(int *V, int inicio, int fim);\n"
            "void quickSort(int *V, int inicio, int fim);"
        ),
        alternativas=[
            "Apenas o **Merge Sort** garante $O(N \\log N)$ no pior caso; **Bubble, Insertion e Merge** são estáveis (enquanto **Selection e Quick** não são); **Selection Sort** é sempre $O(N^2)$; e **Insertion Sort** é online e atinge $O(N)$ no melhor caso",
            "Apenas o **Quick Sort** garante $O(N \\log N)$ no pior caso e é estável",
            "**Selection Sort** tem melhor caso $O(N)$ e **Bubble Sort** tem pior caso $O(N \\log N)$",
            "**Merge Sort** não usa memória auxiliar ($O(1)$) e **Insertion Sort** não é estável",
            "Todos os 5 algoritmos são estáveis e têm complexidade média $O(N \\log N)$",
        ],
        correta_indice=0,
        explicacao="Consolidando as Aulas 5, 7 e 8: (1) Merge Sort é o único dos 5 com garantia O(N log N) em TODOS os casos (melhor, médio e pior), ao custo de memória extra O(N) via `malloc`; (2) Bubble, Insertion e Merge são Estáveis, enquanto Selection e Quick NÃO são; (3) Selection Sort é sempre O(N^2); (4) Insertion Sort é Estável, Online e executa em O(N) quando o vetor já está ordenado.",
        fonte="Prof. Luiz Guilherme (MULTIVIX) — Aulas 5, 7 e 8 (Revisão Geral)",
    ),
]


SIMULADO_RC1: list[QuestaoSimulado] = [
    QuestaoSimulado(
        id=f"rc1_q{i:02d}",
        numero=i,
        tema=item["tema"],
        dificuldade=item["dificuldade"],
        enunciado=item["enunciado"],
        codigo_c=item.get("codigo", ""),
        alternativas=item["alternativas"],
        correta_indice=item["correta_indice"],
        explicacao=item["explicacao"],
        fonte=item["fonte"],
    )
    for i, item in enumerate(
        [
            {
                "tema": "Aula 5 — IPv4 em 32 bits e Notação Decimal-Ponto",
                "dificuldade": "Fácil",
                "enunciado": "De acordo com os slides 5 e 6 da Aula 5 (Prof. Luiz Guilherme / MULTIVIX), como é formado um endereço IPv4, qual é o número total de combinações possíveis e qual é a representação binária exata de `192.168.1.1`?",
                "alternativas": [
                    "É um número de 64 bits dividido em 8 octetos; total de 2^64 endereços",
                    "É um número inteiro de 32 bits dividido em 4 octetos de 8 bits (0 a 255), totalizando 2^32 (~4,3 bilhões de endereços), sendo `192.168.1.1` = `11000000.10101000.00000001.00000001`",
                    "É um número de 48 bits em hexadecimal gravado na placa de rede",
                    "É composto por 4 octetos que variam de 0 a 1000, totalizando 1 milhão de endereços",
                    "`192.168.1.1` em binário é `11111111.11111111.00000001.00000001`",
                ],
                "correta_indice": 1,
                "explicacao": "Conforme os slides 5 e 6 da Aula 5: o IPv4 possui 32 bits (2^32 ≈ 4,3 bilhões de endereços) divididos em 4 octetos de 8 bits (0 a 255). Convertendo: 192 = 11000000, 168 = 10101000, 1 = 00000001, 1 = 00000001.",
                "fonte": "Slides Prof. Luiz Guilherme (MULTIVIX) — Aula 5: Endereçamento IP, pp. 5–6",
            },
            {
                "tema": "Aula 5 e 6 — Pesos Binários de um Octeto",
                "dificuldade": "Fácil",
                "enunciado": "Usando a tabela de pesos binários de um octeto (`128 | 64 | 32 | 16 | 8 | 4 | 2 | 1` — Aula 5 slide 9 e Aula 6 slides 3 a 5), quais são os valores decimais dos octetos binários `10000010` e `11100000`, respectivamente?",
                "alternativas": [
                    "`129` e `192`",
                    "`130` (128 + 2) e `224` (128 + 64 + 32)",
                    "`132` e `240`",
                    "`66` e `248`",
                    "`168` e `252`",
                ],
                "correta_indice": 1,
                "explicacao": "Somando os pesos onde o bit vale 1: em `10000010` temos `128 + 2 = 130` (slide 3 da Aula 6); em `11100000` temos os três primeiros bits ligados `128 + 64 + 32 = 224` (slides 4 e 5 da Aula 6, correspondente a /27).",
                "fonte": "Slides Prof. Luiz Guilherme (MULTIVIX) — Aula 6: Sub-redes, pp. 3–5",
            },
            {
                "tema": "Aula 5 — Network ID vs Host ID e Papel da Máscara",
                "dificuldade": "Fácil",
                "enunciado": "Nos slides 7, 10 a 12 e 25 a 30 da Aula 5, vemos a divisão do IP em Identificador de Rede (Network ID) e Identificador de Host (Host ID) no exemplo `IP: 192.168.1.10` com `Máscara: 255.255.255.0`. Qual alternativa está CORRETA?",
                "alternativas": [
                    "Onde a máscara tem bits 0 (`0`) é a porção de Rede, e onde tem bits 1 (`255`) é a porção de Host",
                    "A máscara funciona como um filtro/gabarito: onde tem bits 1 (`255`) trava o endereço da Rede (`192.168.1` — a 'rua') e onde tem bits 0 (`0`) define o Host (`.10` — o 'número da casa', variando de 1 a 254)",
                    "A máscara serve apenas para criptografar a senha do Wi-Fi",
                    "Na máscara `255.255.255.0`, apenas o primeiro octeto (`192`) identifica a rede",
                    "Dispositivos na mesma rede local devem ter o mesmo Host ID e Network IDs diferentes",
                ],
                "correta_indice": 1,
                "explicacao": "Conforme os slides 10–12 e 25–30 da Aula 5: todos os bits 1 da máscara (255) identificam a Rede (`192.168.1`, compartilhada por todos os vizinhos da LAN) e os bits 0 identificam o Host (`.10`, único para cada máquina de 1 a 254).",
                "fonte": "Slides Prof. Luiz Guilherme (MULTIVIX) — Aula 5: Endereçamento IP, pp. 7, 10–12, 25–30",
            },
            {
                "tema": "Aula 5 — Gateway Padrão e Roteadores (Financeiro vs Vendas)",
                "dificuldade": "Média",
                "enunciado": "Nos slides 14 a 18 da Aula 5, temos a Rede A (Financeiro: `192.168.1.0 / 255.255.255.0`, Gateway `192.168.1.1`) e a Rede B (Vendas: `192.168.2.0 / 255.255.255.0`, Gateway `192.168.2.1`). O que acontece quando o PC `192.168.1.5` quer enviar um pacote para `192.168.2.10` (ou para o Google `8.8.8.8`)?",
                "alternativas": [
                    "O PC envia o pacote diretamente pela placa de rede local sem passar pelo Gateway, pois ambos começam com `192.168`",
                    "Pela máscara `255.255.255.0`, o PC percebe que o destino está fora da sua rede `192.168.1.0` e envia o pacote ao seu Gateway Padrão (`192.168.1.1`); o roteador consulta sua tabela de roteamento e encaminha para a Rede B (`192.168.2.10`) ou para a Internet (`8.8.8.8`)",
                    "A comunicação é bloqueada porque roteadores só conversam com computadores da mesma sub-rede",
                    "O PC altera sua própria máscara para `0.0.0.0` automaticamente",
                    "O pacote é descartado porque duas faixas de IP distintas nunca podem se comunicar",
                ],
                "correta_indice": 1,
                "explicacao": "Exatamente como explicado nos slides 14 a 18 da Aula 5: a máscara informa quem está na 'vizinhança'. Quando o destino está em outra sub-rede (`192.168.2.10` ou `8.8.8.8`), o PC entrega ao Gateway Padrão (`192.168.1.1`), que é o roteador encarregado de conectar redes diferentes.",
                "fonte": "Slides Prof. Luiz Guilherme (MULTIVIX) — Aula 5: Endereçamento IP, pp. 14–18",
            },
            {
                "tema": "Aula 5 — Classes de Endereços IP (A, B, C, D e E) e IPs Privados",
                "dificuldade": "Média",
                "enunciado": "Com base nos slides 20 e 21 da Aula 5, assinale a alternativa que relaciona CORRETAMENTE as Classes de IP pelo primeiro octeto, suas máscaras padrão e suas faixas privadas:",
                "alternativas": [
                    "Classe A: 192–223 | Classe B: 0–127 | Classe C: 128–191",
                    "Classe A: 0–127 (máscara 255.0.0.0, privado 10.0.0.0–10.255.255.255) | Classe B: 128–191 (máscara 255.255.0.0, privado 172.16.0.0–172.31.255.255) | Classe C: 192–223 (máscara 255.255.255.0, privado 192.168.0.0–192.168.255.255) | Classe D: 224–239 (Multicast) | Classe E: 240–255 (Experimental)",
                    "Classe D é usada para redes domésticas pequenas e Classe C é reservada para Multicast",
                    "Classe E (240–255) é a faixa padrão de todos os roteadores Wi-Fi residenciais",
                    "A faixa privada da Classe B vai de 172.0.0.0 até 172.255.255.255",
                ],
                "correta_indice": 1,
                "explicacao": "Conforme os slides 20 e 21 da Aula 5: Classe A (0–127, 255.0.0.0, privado 10.x.x.x), Classe B (128–191, 255.255.0.0, privado 172.16.0.0 a 172.31.255.255), Classe C (192–223, 255.255.255.0, privado 192.168.x.x), Classe D (224–239, Multicast) e Classe E (240–255, experimental).",
                "fonte": "Slides Prof. Luiz Guilherme (MULTIVIX) — Aula 5: Endereçamento IP, pp. 20–21",
            },
            {
                "tema": "Aula 5 — Unicast, Broadcast, Multicast e Multihomed",
                "dificuldade": "Fácil",
                "enunciado": "Nos slides 22 a 24 da Aula 5, são definidos os conceitos de Unicast, Broadcast, Multicast e Multihomed. Qual alternativa descreve corretamente **Multicast** e **Multihomed**?",
                "alternativas": [
                    "Multicast envia pacotes para absolutamente todos os PCs da Internet; Multihomed é um PC sem placa de rede",
                    "Multicast é a comunicação 'um para muitos' para um grupo específico que assinou um endereço Classe D (ex.: Streaming IPTV); Multihomed é um dispositivo (servidor/roteador) com múltiplas interfaces conectadas a redes diferentes para redundância ou balanceamento de carga",
                    "Multicast é comunicação ponto a ponto (PC1 -> PC2) e Multihomed é o envio de ARP para 192.168.1.255",
                    "Multihomed refere-se exclusivamente a cabos coaxiais antigos",
                    "Multicast utiliza apenas endereços da Classe A (10.0.0.0)",
                ],
                "correta_indice": 1,
                "explicacao": "Nos slides 22, 23 e 24 da Aula 5: Unicast é ponto a ponto (PC1 -> PC2); Broadcast envia para todos da rede (ex: ARP em 192.168.1.255); Multicast envia para um grupo específico em endereço Classe D (Streaming IPTV); e Multihomed é um servidor/roteador com múltiplas placas de rede em redes distintas.",
                "fonte": "Slides Prof. Luiz Guilherme (MULTIVIX) — Aula 5: Endereçamento IP, pp. 22–24",
            },
            {
                "tema": "Aula 5 — CIDR e Super-rede /23 (255.255.254.0) vs /24",
                "dificuldade": "Média",
                "enunciado": "Nos slides 35 a 40 da Aula 5, analisamos o IP `192.168.1.1` com a máscara `255.255.254.0` (`/23`). Qual é o efeito prático dessa máscara `/23` em comparação com a máscara `/24` (`255.255.255.0`)?",
                "alternativas": [
                    "Divide a rede em duas redes menores de 126 hosts cada",
                    "Empresta 1 bit da rede para o host (23 bits de rede e 9 de host), unindo `192.168.0.0/24` e `192.168.1.0/24` em uma única rede lógica com 510 hosts (`2^9 - 2`), faixa de `192.168.0.1` a `192.168.1.254` e Broadcast `192.168.1.255`, permitindo que `192.168.0.50` fale direto com `192.168.1.100` sem roteador",
                    "Mantém 254 hosts, mudando apenas o endereço do Gateway",
                    "Bloqueia todos os IPs terminados em número par",
                    "Exige dois roteadores para comunicar `192.168.0.50` com `192.168.0.51`",
                ],
                "correta_indice": 1,
                "explicacao": "Conforme a tabela do slide 39 e o resumo do slide 40 da Aula 5: `/23` (`255.255.254.0`) tem 23 bits de rede e 9 bits de host (`2^9 - 2 = 510` hosts), unindo as duas 'ruas' `192.168.0.x` e `192.168.1.x` num único condomínio de `192.168.0.0` a `192.168.1.255`.",
                "fonte": "Slides Prof. Luiz Guilherme (MULTIVIX) — Aula 5: Endereçamento IP, pp. 35–40",
            },
            {
                "tema": "Aula 6 — Regra de Ouro da Máscara e Capacidade (/26)",
                "dificuldade": "Fácil",
                "enunciado": "De acordo com os slides 6, 7 e 12 da Aula 6 (Sub-redes), para um prefixo `/26`, quantos bits pertencem à rede, quantos pertencem ao host ($h = 32 - \text{prefixo}$), qual é a máscara decimal e qual é a 'Regra de Ouro' sobre os bits da máscara?",
                "alternativas": [
                    "24 bits de rede, 8 de host, máscara 255.255.255.0; zeros podem ser intercalados livremente com uns",
                    "26 bits de rede + 6 bits de host (`2^6 = 64` total, `62` hosts utilizáveis), máscara `255.255.255.192` (`128 + 64 = 192` no 4º octeto), e a Regra de Ouro afirma que zeros NUNCA podem ficar no meio da máscara (ou é tudo 1 à esquerda ou tudo 0 à direita a partir da quebra)",
                    "26 bits de host + 6 bits de rede, máscara 255.255.192.0",
                    "26 bits de rede + 6 de host, totalizando 126 hosts utilizáveis",
                    "Máscara 255.255.255.224 com 30 hosts utilizáveis",
                ],
                "correta_indice": 1,
                "explicacao": "Nos slides 6, 7 e 12 da Aula 6: `/26` = 26 bits `1` (rede) e `h = 32 - 26 = 6` bits `0` (host). No 4º octeto (`11000000`), `128 + 64 = 192` -> `255.255.255.192`. Total = `2^6 = 64` endereços e `64 - 2 = 62` hosts utilizáveis.",
                "fonte": "Slides Prof. Luiz Guilherme (MULTIVIX) — Aula 6: Sub-redes, pp. 6–7, 12",
            },
            {
                "tema": "Aula 6 — Quantidade de Sub-redes e Fórmula Mágica do Salto",
                "dificuldade": "Média",
                "enunciado": "Segundo os slides 9, 10, 13 e 24 da Aula 6 (Engenharia Reversa), se uma máscara de Classe C termina com `.192` (`/26`), quais são: (1) o tamanho do bloco (O Salto), (2) quantas sub-redes exclusivas ela cria a partir de um `/24` e (3) quantos hosts válidos existem por sub-rede?",
                "alternativas": [
                    "Salto = 128 | 2 sub-redes | 126 hosts válidos",
                    "Salto = 64 (`256 - 192`) | 4 sub-redes (`256 / 64` ou `2^(26-24) = 2^2`) | 62 hosts válidos por sub-rede (`64 - 2`)",
                    "Salto = 32 (`256 - 224`) | 8 sub-redes | 30 hosts válidos",
                    "Salto = 192 | 1 sub-rede | 190 hosts válidos",
                    "Salto = 16 | 16 sub-redes | 14 hosts válidos",
                ],
                "correta_indice": 1,
                "explicacao": "Reproduzindo o Desafio Final (slides 23 e 24 da Aula 6): (1) O Salto = `256 - 192 = 64`; (2) Sub-redes geradas = `256 / 64 = 4` (ou `2^2 = 4` bits emprestados); (3) Hosts válidos = `Salto - 2 = 64 - 2 = 62` IPs disponíveis para máquinas em cada sub-rede.",
                "fonte": "Slides Prof. Luiz Guilherme (MULTIVIX) — Aula 6: Sub-redes, pp. 9–10, 13, 23–24",
            },
            {
                "tema": "Aula 6 — Desafio 1: Sub-rede de 192.168.0.20/26",
                "dificuldade": "Média",
                "enunciado": "No Desafio 1 da Aula 6 (Slides 14, 15, 19 e 20): um computador opera com o IP `192.168.0.20/26`. Você precisa conectar uma nova máquina na MESMA sub-rede, sem usar roteador. Qual dos IPs abaixo funciona e qual é a faixa completa dessa sub-rede?",
                "alternativas": [
                    "`192.168.0.140` (pertence à 1ª sub-rede de .0 a .192)",
                    "`192.168.0.55` — pois o IP `.20` pertence à 1ª sub-rede (Rede `192.168.0.0`, Hosts utilizáveis de `192.168.0.1` até `192.168.0.62`, Broadcast `192.168.0.63`), enquanto `.99` e `.140` estão em sub-redes isoladas",
                    "`192.168.0.99` (pois todos os IPs abaixo de .100 ficam na primeira sub-rede)",
                    "`192.168.0.63` (pois .63 é um endereço de host utilizável normal)",
                    "`192.168.0.64` (pois .64 é o último host da primeira sub-rede)",
                ],
                "correta_indice": 1,
                "explicacao": "Conforme a Tabela de Roteamento do slide 15 e o gabarito do slide 20 (Aula 6): com salto 64, a 1ª sub-rede é `192.168.0.0`, seus hosts válidos vão de `.1` a `.62` e seu Broadcast é `.63`. Tanto `.20` quanto `.55` estão entre `.1` e `.62`, conversando direto sem roteador!",
                "fonte": "Slides Prof. Luiz Guilherme (MULTIVIX) — Aula 6: Sub-redes, pp. 14–15, 19–20",
            },
            {
                "tema": "Aula 6 — Rede, Broadcast e Faixa Utilizável de 192.168.10.130/26",
                "dificuldade": "Média",
                "enunciado": "Nos slides 10 e 11 da Aula 6, analisamos o endereço `192.168.10.130/26`. Como os inícios de bloco possíveis para `/26` (salto 64) são `.0, .64, .128, .192` e `128 <= 130 < 192`, quais são a Rede, o Primeiro Host, o Último Host e o Broadcast desse bloco?",
                "alternativas": [
                    "Rede: `192.168.10.0` | 1º Host: `.1` | Último Host: `.126` | Broadcast: `.127`",
                    "Rede: `192.168.10.128` | 1º Host: `192.168.10.129` | Último Host: `192.168.10.190` | Broadcast: `192.168.10.191`",
                    "Rede: `192.168.10.64` | 1º Host: `.65` | Último Host: `.190` | Broadcast: `.191`",
                    "Rede: `192.168.10.130` | 1º Host: `.131` | Último Host: `.192` | Broadcast: `.193`",
                    "Rede: `192.168.10.192` | 1º Host: `.193` | Último Host: `.254` | Broadcast: `.255`",
                ],
                "correta_indice": 1,
                "explicacao": "Exatamente como na tabela do slide 11 da Aula 6: o bloco que contém `.130` começa em `192.168.10.128` (Rede) e termina antes de `.192`, ou seja, o Broadcast é `192.168.10.191`, o 1º host é `.129` (Rede + 1) e o último host é `.190` (Broadcast - 1).",
                "fonte": "Slides Prof. Luiz Guilherme (MULTIVIX) — Aula 6: Sub-redes, pp. 10–11",
            },
            {
                "tema": "Aula 6 — Desafio 2: Sub-rede Classe B no 3º Octeto (172.16.40.30)",
                "dificuldade": "Difícil",
                "enunciado": "No Desafio 2 da Aula 6 (Slides 16, 17, 21 e 22): analisando o IP `172.16.40.30` com a máscara `255.255.192.0`, qual endereço de Broadcast o sistema utilizará para enviar uma mensagem a todos os computadores APENAS da sub-rede deste IP?",
                "alternativas": [
                    "`172.16.255.255`",
                    "`172.16.127.255`",
                    "`172.16.63.255` — pois o octeto misto é o 3º octeto (`192`, salto `256 - 192 = 64`), o valor `40` cai no 1º bloco (`172.16.0.0` até a próxima rede `172.16.64.0`), e o Broadcast (`Próxima Rede - 1`) é `172.16.63.255`",
                    "`172.16.40.255`",
                    "`172.16.191.255`",
                ],
                "correta_indice": 2,
                "explicacao": "Conforme explicado nos slides 16, 17, 21 e 22 da Aula 6: em `255.255.192.0`, `172.16` são intocáveis e o Octeto Misto é o 3º octeto (`192`), dando Salto = `64` no 3º octeto (`0.0`, `64.0`, `128.0`, `192.0`). Como `40` está entre `0` e `63`, pertence à rede `172.16.0.0`, cujo Broadcast (`64.0 - 1`) é `172.16.63.255`!",
                "fonte": "Slides Prof. Luiz Guilherme (MULTIVIX) — Aula 6: Sub-redes, pp. 16–17, 21–22",
            },
            {
                "tema": "Aula 6 — As 3 Regras de Ouro do Roteamento",
                "dificuldade": "Fácil",
                "enunciado": "No slide 18 da Aula 6 ('As 3 Regras de Ouro do Roteamento'), quais são as três regras práticas para eliminar alternativas erradas em provas de sub-redes?",
                "alternativas": [
                    "Rede é sempre ímpar, Broadcast é sempre par e ambos podem ser usados em PCs",
                    "(1) Não existe Sub-rede Ímpar (no octeto que varia, o endereço de Rede é sempre PAR: 0, 64, 128...); (2) Não existe Broadcast Par (no octeto que varia, o Broadcast é sempre ÍMPAR: 63, 127, 255...); (3) Os 2 Intocáveis (Network ID e Broadcast nunca podem ser atribuídos a computadores)",
                    "Toda sub-rede começa em .1 e termina em .254",
                    "O Broadcast é sempre igual ao endereço do Gateway Padrão",
                    "Apenas IPs ímpares podem navegar na Internet",
                ],
                "correta_indice": 1,
                "explicacao": "Reproduzindo os 3 cartões do slide 18 da Aula 6: (1) Não existe Sub-rede Ímpar (Rede é sempre par no octeto misto); (2) Não existe Broadcast Par (Broadcast = Próxima Rede - 1 é sempre ímpar no octeto misto); (3) Os 2 Intocáveis (Rede e Broadcast jamais podem ser atribuídos a máquinas).",
                "fonte": "Slides Prof. Luiz Guilherme (MULTIVIX) — Aula 6: Sub-redes, p. 18",
            },
            {
                "tema": "Aula 6 — Tabela de Consulta Rápida (/24 a /30)",
                "dificuldade": "Média",
                "enunciado": "Consultando a relação entre CIDR, Máscara, Total e Hosts Utilizáveis (Slide 8 da Aula 6), qual máscara e quantos hosts utilizáveis correspondem aos prefixos `/27` e `/30`, respectivamente?",
                "alternativas": [
                    "`/27` -> `255.255.255.224` (30 hosts) | `/30` -> `255.255.255.252` (2 hosts)",
                    "`/27` -> `255.255.255.192` (62 hosts) | `/30` -> `255.255.255.248` (6 hosts)",
                    "`/27` -> `255.255.255.240` (14 hosts) | `/30` -> `255.255.255.254` (1 host)",
                    "`/27` -> `255.255.255.128` (126 hosts) | `/30` -> `255.255.255.224` (30 hosts)",
                    "`/27` -> `255.255.255.224` (32 hosts) | `/30` -> `255.255.255.252` (4 hosts)",
                ],
                "correta_indice": 0,
                "explicacao": "Conforme a Tabela de Consulta Rápida (slide 8 da Aula 6): `/27` tem máscara `255.255.255.224`, bloco total de 32 e `30` hosts utilizáveis; `/30` tem máscara `255.255.255.252`, bloco total de 4 e `2` hosts utilizáveis (ideal para enlaces ponto a ponto entre dois roteadores).",
                "fonte": "Slides Prof. Luiz Guilherme (MULTIVIX) — Aula 6: Sub-redes, p. 8",
            },
            {
                "tema": "Fundamentos: Comutação de Pacotes e Atrasos",
                "dificuldade": "Fácil",
                "enunciado": "Quais são os 4 componentes que formam o atraso nodal total de um pacote em um roteador e qual fórmula calcula o atraso de transmissão?",
                "alternativas": [
                    "Apenas atraso de DNS e HTTP",
                    "Processamento, Fila, Transmissão (d_trans = L / R) e Propagação (d_prop = d / s)",
                    "Encapsulamento, ARP, MAC e VLAN",
                    "Apenas largura de banda multiplicada pela distância",
                    "Transmissão (d / s) e Propagação (L / R)",
                ],
                "correta_indice": 1,
                "explicacao": "O atraso em cada salto soma processamento (d_proc), fila (d_fila), transmissão (L bits / R bps) e propagação no meio físico (distância d / velocidade s).",
                "fonte": "RC1 — Módulo 1: Fundamentos e Atrasos",
            },
            {
                "tema": "Modelo OSI, Pilha TCP/IP e Encapsulamento",
                "dificuldade": "Fácil",
                "enunciado": "Quais são as PDUs (Unidades de Dados de Protocolo) das camadas de Aplicação, Transporte (TCP), Rede e Enlace, e em quais camadas operam um Switch L2 e um Roteador?",
                "alternativas": [
                    "Quadro, Pacote, Segmento, Bits | Switch na L3 e Roteador na L2",
                    "Mensagem, Segmento, Pacote/Datagrama, Quadro (Frame) | Switch opera na Camada 2 (Enlace/MAC) e Roteador opera na Camada 3 (Rede/IP)",
                    "Bits, Socket, Quadro, Pacote | Ambos operam na Camada 7",
                    "Segmento, Mensagem, Quadro, Pacote | Switch opera na Camada 1",
                    "Pacote, Quadro, Bits, Segmento | Roteador opera na Camada 2",
                ],
                "correta_indice": 1,
                "explicacao": "De cima para baixo: Aplicação (Mensagem) -> Transporte (Segmento) -> Rede (Pacote IP, roteado na Camada 3 por Roteadores) -> Enlace (Quadro/Frame, comutado na Camada 2 por Switches via endereço MAC).",
                "fonte": "RC1 — Módulo 2: Modelo OSI e TCP/IP",
            },
            {
                "tema": "Camada de Aplicação: DNS e HTTP",
                "dificuldade": "Fácil",
                "enunciado": "Qual é a hierarquia de servidores consultados em uma resolução DNS completa e o que representam os códigos HTTP `200`, `301`, `404` e `500`?",
                "alternativas": [
                    "DNS: Switch -> Roteador -> Modem | HTTP: todos indicam erro",
                    "DNS: Servidor Raiz (.) -> Servidor TLD (.com/.br) -> Servidor Autoritativo (porta 53/UDP) | HTTP: 200 OK (sucesso), 301 (redirecionamento), 404 Not Found (erro do cliente) e 500 (erro interno do servidor)",
                    "DNS usa porta 80/TCP e HTTP usa porta 53/UDP",
                    "O DNS traduz endereço MAC em endereço IP na LAN",
                    "O código HTTP 404 indica que o servidor processou a página com sucesso",
                ],
                "correta_indice": 1,
                "explicacao": "O DNS traduz nomes de domínio em IPs consultando Raiz -> TLD -> Autoritativo (53/UDP). No HTTP: 2xx = sucesso (200), 3xx = redirecionamento (301), 4xx = erro do cliente (404), 5xx = erro do servidor (500).",
                "fonte": "RC1 — Módulo 3: Camada de Aplicação",
            },
            {
                "tema": "Camada de Transporte: TCP (3-Way Handshake) vs UDP",
                "dificuldade": "Média",
                "enunciado": "Como o TCP estabelece conexão confiável antes de transferir dados e por que aplicações de tempo real (VoIP, streaming ao vivo, jogos) preferem o UDP?",
                "alternativas": [
                    "TCP usa GET -> 200 -> FIN; UDP é mais lento que o TCP",
                    "O TCP realiza o Three-Way Handshake (`SYN` -> `SYN-ACK` -> `ACK`) garantindo entrega ordenada e sem perdas; já o UDP é sem conexão (connectionless), não tem atraso de handshake nem bloqueio por retransmissão e possui cabeçalho mínimo de 8 bytes",
                    "O UDP realiza handshake de 4 vias e criptografa pacotes",
                    "O TCP não utiliza números de porta",
                    "Tanto o TCP quanto o UDP descartam pacotes fora de ordem sem avisar",
                ],
                "correta_indice": 1,
                "explicacao": "O TCP sincroniza números de sequência via SYN, SYN-ACK e ACK e controla fluxo/congestionamento. O UDP envia datagramas direto sem handshake e sem reter pacotes por perda anterior, ideal para baixa latência.",
                "fonte": "RC1 — Módulo 4: Camada de Transporte",
            },
            {
                "tema": "Camada de Enlace: Endereço MAC e Protocolo ARP",
                "dificuldade": "Média",
                "enunciado": "Quando o PC `192.168.1.10` precisa enviar um pacote para `192.168.1.20` na mesma LAN (mesma máscara `255.255.255.0`), como ele descobre o endereço físico MAC de 48 bits do destinatário?",
                "alternativas": [
                    "Envia o pacote para o Gateway Padrão descobrir na Internet",
                    "Usa o protocolo ARP: envia um ARP Request em Broadcast (`FF:FF:FF:FF:FF:FF`) perguntando quem tem `192.168.1.20`, e o dono responde com um ARP Reply em Unicast informando seu endereço MAC",
                    "Consulta o servidor DNS na porta 53",
                    "Calcula o MAC multiplicando o IP por 48",
                    "Não precisa de endereço MAC para enviar quadros Ethernet na LAN",
                ],
                "correta_indice": 1,
                "explicacao": "Mesmo conhecendo o IP de destino na LAN, a placa de rede precisa preencher o MAC de destino no quadro Ethernet. O protocolo ARP descobre esse MAC enviando ARP Request em broadcast e recebendo ARP Reply em unicast.",
                "fonte": "RC1 — Módulo 7: Camada de Enlace e ARP",
            },
            {
                "tema": "Autoaprendizado de Switch L2 vs Roteamento L3",
                "dificuldade": "Difícil",
                "enunciado": "Como um Switch Ethernet constrói sua tabela MAC e o que muda em um pacote quando ele atravessa um Roteador da Rede A (`192.168.1.0/24`) para a Rede B (`192.168.2.0/24`, sem NAT)?",
                "alternativas": [
                    "O Switch aprende pelo MAC de destino; o Roteador troca os IPs e mantém o mesmo MAC ponta a ponta",
                    "O Switch aprende associando o MAC de ORIGEM de cada quadro à porta de entrada; e ao atravessar o Roteador, os endereços IP de origem e destino permanecem iguais ponta a ponta, enquanto os endereços MAC do quadro mudam a cada salto (enlace)",
                    "O Switch e o Roteador funcionam exatamente da mesma forma e ambos alteram o número de porta TCP",
                    "O Roteador faz flooding em broadcast para todas as redes da Internet",
                    "Os endereços MAC têm 32 bits e atravessam roteadores sem alteração",
                ],
                "correta_indice": 1,
                "explicacao": "Switches L2 aprendem lendo o MAC de origem na porta onde o quadro entrou. Já os quadros L2 (e seus MACs) valem apenas no enlace local: ao cruzar o roteador, o quadro antigo é removido e um novo quadro L2 é montado para o próximo enlace, mantendo o pacote IP original.",
                "fonte": "RC1 — Módulos 5 e 7: Roteadores e Camada de Enlace",
            },
        ],
        start=1,
    )
]


SIMULADO_MLP3_CSHARP: list[QuestaoSimulado] = [
    QuestaoSimulado(
        id=f"mlp3_q{i:02d}",
        numero=i,
        **dados,
    )
    for i, dados in enumerate(
        [
            {
                "tema": "Aula 1 — Linguagem C# vs Plataforma .NET e CLI dotnet",
                "dificuldade": "Fácil",
                "enunciado": "De acordo com o Tutorial da Aula 1 (Prof. Antonio Izo Júnior, p. 2), qual é a diferença conceitual entre C# e .NET, e quais comandos de terminal verificam a instalação, criam e executam um projeto de console?",
                "codigo_c": "dotnet --version\ndotnet new console -n MeuPrimeiroApp\ndotnet run --project MeuPrimeiroApp",
                "alternativas": [
                    "C# é a linguagem em que escrevemos as instruções e .NET é a plataforma/conjunto de ferramentas que constrói e executa o programa; os comandos são `dotnet --version`, `dotnet new console -n MeuPrimeiroApp` e `dotnet run --project MeuPrimeiroApp`",
                    "C# é o sistema operacional e .NET é um banco de dados relacional",
                    "C# e .NET são navegadores web; usa-se `npm start` para compilar `Program.cs`",
                    "O arquivo principal de um projeto C# chama-se `index.html` e não precisa do SDK do .NET",
                    "`dotnet new console` apaga o projeto e `dotnet --version` formata o disco",
                ],
                "correta_indice": 0,
                "explicacao": "Conforme a Página 2 do Tutorial Aula 1: C# é a linguagem para escrever as instruções e o .NET é o conjunto de ferramentas e ambiente para construir e rodar o programa via `dotnet new console` e `dotnet run`.",
                "fonte": "Prof. Antonio Izo Júnior — Tutorial Aula 1 (C#.NET), p. 2",
            },
            {
                "tema": "Aula 1 — Variáveis, Tipos de Dados e Convenção camelCase",
                "dificuldade": "Fácil",
                "enunciado": "Analise as declarações abaixo retiradas da Figura 2 do Tutorial Aula 1. Quais tipos de dados representam, respectivamente, texto, número inteiro, número com casas decimais e valor lógico, e qual é a convenção de nomenclatura recomendada para variáveis em C#?",
                "codigo_c": "string nome = \"Ana\";\nint idade = 20;\ndouble altura = 1.68;\nbool gostaDeCSharp = true;",
                "alternativas": [
                    "`char`, `float`, `long` e `bit` — convenção UPPER_CASE",
                    "`string`, `int`, `double` e `bool` — convenção `camelCase` (a primeira palavra começa com minúscula e as seguintes começam com maiúscula, como `nomeDoCliente`, `totalCompra` e `gostaDeCSharp`)",
                    "`text`, `integer`, `decimal` e `boolean` — convenção kebab-case (`nome-do-cliente`)",
                    "`var`, `let`, `const` e `function` — em C# variáveis não possuem tipo",
                    "`string` guarda números inteiros e `int` guarda textos entre aspas",
                ],
                "correta_indice": 1,
                "explicacao": "Conforme a Página 3 do Tutorial Aula 1: `string` representa texto, `int` inteiros, `double` números com casas decimais e `bool` verdadeiro/falso (`true`/`false`), usando `camelCase` para nomes claros de variáveis.",
                "fonte": "Prof. Antonio Izo Júnior — Tutorial Aula 1 (C#.NET), p. 3",
            },
            {
                "tema": "Aula 1 — Entrada, Coalescência Nula (??) e Interpolação ($)",
                "dificuldade": "Fácil",
                "enunciado": "No trecho da Figura 3 do Tutorial Aula 1 reproduzido abaixo, qual é a função exata do operador `??` e do símbolo `$` antes das aspas?",
                "codigo_c": "Console.Write(\"Qual é o seu nome? \");\nstring nome = Console.ReadLine() ?? \"visitante\";\nConsole.WriteLine($\"Olá, {nome}!\");",
                "alternativas": [
                    "`??` encerra o programa se o usuário apertar Enter; `$` converte o texto em moeda Real (R$)",
                    "`??` oferece um texto padrão (`\"visitante\"`) caso `Console.ReadLine()` retorne `null`; e `$` habilita a interpolação de strings, permitindo inserir o valor da variável `{nome}` diretamente dentro do texto",
                    "`??` compara duas strings; `$` declara uma variável global estática",
                    "`??` apaga o console; `$` obriga o usuário a digitar um número inteiro",
                    "Ambos são comentários ignorados pelo compilador do C#",
                ],
                "correta_indice": 1,
                "explicacao": "Conforme a Página 3 do Tutorial Aula 1: `Console.ReadLine()` lê uma linha digitada, `??` oferece um valor padrão caso não haja entrada (`null`), e `$` antes das aspas ativa a interpolação de strings com `{nome}`.",
                "fonte": "Prof. Antonio Izo Júnior — Tutorial Aula 1 (C#.NET), p. 3",
            },
            {
                "tema": "Aula 1 — Operadores Relacionais: Comparação (==) vs Atribuição (=)",
                "dificuldade": "Fácil",
                "enunciado": "Ao tomar decisões com `if` e `else` em C# (Tutorial Aula 1, p. 4), qual é a diferença crítica entre os operadores `==` e `=`?",
                "codigo_c": "int idade = 18;\nif (idade >= 18)\n{\n    Console.WriteLine(\"Maior de idade\");\n}",
                "alternativas": [
                    "Não há diferença: ambos comparam dois valores dentro do `if`",
                    "`==` compara dois valores (retornando `true` ou `false`), enquanto `=` atribui (guarda) um valor dentro de uma variável",
                    "`=` compara números inteiros e `==` só funciona para comparar textos",
                    "`==` soma dois valores e `!=` multiplica dois valores",
                    "Em C#, o operador `>=` significa 'menor que'",
                ],
                "correta_indice": 1,
                "explicacao": "Como destacado na Página 4 do Tutorial Aula 1 ('Atenção: em C#, == compara valores; = atribui um valor'), usar `=` dentro da condição de um `if` em C# gera erro de compilação porque `if` exige uma expressão booleana.",
                "fonte": "Prof. Antonio Izo Júnior — Tutorial Aula 1 (C#.NET), p. 4",
            },
            {
                "tema": "Aula 1 — Mini Projeto Calculadora de Média, {media:F1} e Ternário",
                "dificuldade": "Média",
                "enunciado": "Analise o código da Calculadora de Média (Figura 8 do Tutorial Aula 1). Se o usuário digitar `7` e `8`, o que será impresso pelas duas últimas linhas e qual é o papel de `{media:F1}` e do operador `? :`?",
                "codigo_c": "double nota1 = double.Parse(Console.ReadLine() ?? \"0\");\ndouble nota2 = double.Parse(Console.ReadLine() ?? \"0\");\ndouble media = (nota1 + nota2) / 2;\nConsole.WriteLine($\"Média: {media:F1}\");\nConsole.WriteLine(media >= 7 ? \"Aprovado\" : \"Estude mais\");",
                "alternativas": [
                    "Imprime `Média: 7,5` (ou `7.5`) e `Aprovado` — pois `{media:F1}` formata o número com 1 casa decimal e o operador ternário `media >= 7 ? \"Aprovado\" : \"Estude mais\"` escolhe o primeiro texto quando a condição é verdadeira",
                    "Imprime `Média: 15` e `Estude mais`, pois a divisão por 2 é ignorada",
                    "Imprime `Média: 7` (sem casas decimais) e lança erro na última linha",
                    "O especificador `:F1` multiplica a média por 10",
                    "O operador `? :` só executa quando a média é menor que zero",
                ],
                "correta_indice": 0,
                "explicacao": "Conforme a Página 5 do Tutorial Aula 1: `(7 + 8) / 2` resulta em `7.5`; `{media:F1}` exibe exatamente 1 casa decimal; e como `7.5 >= 7` é verdadeiro, o operador ternário escolhe o primeiro texto (`\"Aprovado\"`).",
                "fonte": "Prof. Antonio Izo Júnior — Tutorial Aula 1 (C#.NET), p. 5",
            },
            {
                "tema": "Aula 1 — Introdução a Classes, Objetos, Propriedades e Métodos",
                "dificuldade": "Média",
                "enunciado": "Na Seção 7 do Tutorial Aula 1 (Figura 7), o Prof. Antonio Izo Júnior apresenta a classe `Pessoa` abaixo. Na Orientação a Objetos em C#, o que representam os conceitos de Classe, Objeto, Propriedade (`Nome`) e Método (`Apresentar`)?",
                "codigo_c": "class Pessoa\n{\n    public string Nome { get; set; } = \"\";\n    public void Apresentar()\n    {\n        Console.WriteLine($\"Olá, sou {Nome}.\");\n    }\n}",
                "alternativas": [
                    "Classe é o molde que descreve um tipo; Objeto é cada instância criada a partir desse molde; a Propriedade `Nome` guarda informação; e o Método `Apresentar()` executa uma ação",
                    "Classe é uma variável inteira; Objeto é um laço de repetição; e `Apresentar` é o construtor do banco de dados",
                    "`Nome` é um método que não guarda dados e `Apresentar` é uma propriedade estática",
                    "Não é possível criar mais de um objeto a partir da classe `Pessoa`",
                    "A palavra `class` serve apenas para comentar código em C#",
                ],
                "correta_indice": 0,
                "explicacao": "Literalmente como explicado na Página 5 do Tutorial Aula 1: 'Podemos imaginar a classe Pessoa como um molde, e cada pessoa criada a partir dele como um objeto com seus próprios dados. A propriedade Nome guarda informação e o método Apresentar executa uma ação.'",
                "fonte": "Prof. Antonio Izo Júnior — Tutorial Aula 1 (C#.NET), p. 5",
            },
            {
                "tema": "Aula 2 — Coleções Genéricas List<string>, Add() e Count",
                "dificuldade": "Fácil",
                "enunciado": "Observe o código do Slide 3 da Aula 02. Qual valor será exibido por `Console.WriteLine(frutas.Count);` e qual é a função de `<string>`, `Add(...)` e `Count`?",
                "codigo_c": "using System.Collections.Generic;\n\nList<string> frutas = new();\nfrutas.Add(\"maçã\");\nfrutas.Add(\"pera\");\n\nConsole.WriteLine(frutas.Count);",
                "alternativas": [
                    "Exibe `0`, pois `Add` substitui os elementos anteriores",
                    "Exibe `2` — onde `<string>` define que a lista aceita textos, `Add(...)` acrescenta um item ao final da lista e `Count` informa quantos itens existem agora",
                    "Exibe `1`, pois listas em C# começam a contar o `Count` a partir de zero",
                    "Exibe `\"maçã pera\"`, pois `Count` concatena todos os textos",
                    "Gera erro de compilação porque `List<string>` não permite mais de 1 item",
                ],
                "correta_indice": 1,
                "explicacao": "Conforme o Slide 3 da Aula 02: `List<string>` é uma lista de textos, `Add(...)` acrescenta um item ao final da lista e `Count` informa quantos itens existem agora (após 2 adições, `Count` vale `2`).",
                "fonte": "Prof. Antonio Izo Júnior — Slides Aula 02 (C# e .NET), Slide 3",
            },
            {
                "tema": "Aula 2 — Índices Baseados em Zero e Último Índice Válido (Count - 1)",
                "dificuldade": "Média",
                "enunciado": "No Slide 4 da Aula 02 ('Os índices começam em zero — não em um'), executamos o código abaixo. O que é impresso por `Console.WriteLine(cores[0]);`, qual cor fica guardada no índice `1` após `cores[1] = \"amarelo\";`, e qual é a fórmula do último índice válido de qualquer `List<T>`?",
                "codigo_c": "List<string> cores = new()\n{\n    \"azul\", \"verde\", \"roxo\"\n};\n\nConsole.WriteLine(cores[0]);\ncores[1] = \"amarelo\";\ncores.Add(\"vermelho\");",
                "alternativas": [
                    "Imprime `\"verde\"`; o índice 1 vira `\"azul\"`; último índice válido é `Count + 1`",
                    "Imprime `\"azul\"`; o índice 1 (que era `\"verde\"`) passa a guardar `\"amarelo\"`; e o último índice válido de uma lista é sempre `Count - 1`",
                    "Imprime `\"roxo\"`; `cores[1]` apaga a lista; último índice válido é `Count`",
                    "Lança erro na linha `cores[0]` porque o primeiro elemento fica em `cores[1]`",
                    "Ao final do código, `cores.Count` vale `2`",
                ],
                "correta_indice": 1,
                "explicacao": "No Slide 4 da Aula 02: as posições dos três primeiros itens são `0 · 1 · 2`. Portanto, `cores[0]` é `\"azul\"`, `cores[1] = \"amarelo\"` substitui `\"verde\"` por `\"amarelo\"`, e o último índice válido é sempre `Count - 1`.",
                "fonte": "Prof. Antonio Izo Júnior — Slides Aula 02 (C# e .NET), Slide 4",
            },
            {
                "tema": "Aula 2 — Percorrendo uma Lista com foreach: Quando Usar e Quando Não Usar",
                "dificuldade": "Fácil",
                "enunciado": "De acordo com o Slide 5 da Aula 02 ('foreach visita cada item, um por vez'), quando devemos usar o laço `foreach` e para que NÃO devemos usá-lo?",
                "codigo_c": "foreach (string fruta in frutas)\n{\n    Console.WriteLine(fruta);\n}",
                "alternativas": [
                    "Use quando quiser apagar todos os itens da lista dentro do próprio laço",
                    "Use quando quiser fazer algo com todos os itens (visitar um por vez: 1 -> 2 -> 3); NÃO use para alterar a estrutura da lista (adicionar ou remover elementos) enquanto a percorre",
                    "O `foreach` só funciona para listas de números inteiros e não aceita `string`",
                    "O `foreach` percorre a lista de trás para frente automaticamente",
                    "Não é possível chamar `Console.WriteLine` dentro de um `foreach`",
                ],
                "correta_indice": 1,
                "explicacao": "No Slide 5 da Aula 02: 'Use quando: quer fazer algo com todos os itens. Não use para: alterar a estrutura da lista enquanto percorre.' Modificar a lista durante um `foreach` dispara `InvalidOperationException`.",
                "fonte": "Prof. Antonio Izo Júnior — Slides Aula 02 (C# e .NET), Slide 5",
            },
            {
                "tema": "Aula 2 — As 3 Partes do Ciclo while e Prevenção de Loop Infinito",
                "dificuldade": "Fácil",
                "enunciado": "No Slide 6 da Aula 02 ('while repete enquanto a condição for verdadeira'), quais são as 3 partes fundamentais do ciclo `while` e o que acontece se esquecermos a 3ª parte (`entrada = Console.ReadLine();`)?",
                "codigo_c": "Console.WriteLine(\"Digite 0 para sair\");\nstring? entrada = Console.ReadLine();\n\nwhile (entrada != \"0\")\n{\n    Console.WriteLine(\"Você digitou: \" + entrada);\n    entrada = Console.ReadLine();\n}",
                "alternativas": [
                    "(1) Condição: ainda continua?; (2) Corpo: o que se repete?; (3) Atualização: o que muda? — Se a condição nunca mudar dentro do laço, ocorre um loop infinito e o programa nunca sai do `while`",
                    "O `while` em C# sempre para sozinho após 3 repetições, mesmo sem atualizar a variável",
                    "Se esquecermos `entrada = Console.ReadLine();`, o programa não compila",
                    "O laço `while` só executa quando a condição `entrada != \"0\"` é falsa",
                    "As 3 partes do `while` são `try`, `catch` e `finally`",
                ],
                "correta_indice": 0,
                "explicacao": "Exatamente como mostra o quadro do Slide 6 da Aula 02: 1. Condição (ainda continua?), 2. Corpo (o que se repete?) e 3. Atualização (o que muda?). Sem atualização, a condição nunca muda e ocorre loop infinito.",
                "fonte": "Prof. Antonio Izo Júnior — Slides Aula 02 (C# e .NET), Slide 6",
            },
            {
                "tema": "Aula 2 — Validação Segura com int.TryParse(texto, out int numero)",
                "dificuldade": "Média",
                "enunciado": "Analise o código do Slide 7 da Aula 02. O que acontece quando o usuário digita `\"abc\"` e quando digita `\"12\"` ao executarmos este trecho com `int.TryParse`?",
                "codigo_c": "string? texto = Console.ReadLine();\n\nif (int.TryParse(texto, out int numero))\n{\n    Console.WriteLine($\"Você digitou {numero}\");\n}\nelse\n{\n    Console.WriteLine(\"Digite um número válido.\");\n}",
                "alternativas": [
                    "Ao digitar `\"abc\"`, o programa trava com `FormatException`",
                    "Ao digitar `\"abc\"`, `TryParse` retorna `false` e o programa exibe `\"Digite um número válido.\"` sem travar; ao digitar `\"12\"`, `TryParse` retorna `true`, preenche `numero = 12` e exibe `\"Você digitou 12\"`",
                    "Ao digitar `\"12\"`, `TryParse` retorna `false`",
                    "`int.TryParse` converte `\"abc\"` no número `123`",
                    "A palavra-chave `out` impede que a variável `numero` seja usada dentro do `if`",
                ],
                "correta_indice": 1,
                "explicacao": "Conforme o Slide 7 da Aula 02: 'TryParse tenta converter. Se conseguir, retorna verdadeiro; se não, permite mostrar uma mensagem útil. Teste: execute e digite abc, depois 12. O programa continua nos dois casos.'",
                "fonte": "Prof. Antonio Izo Júnior — Slides Aula 02 (C# e .NET), Slide 7",
            },
            {
                "tema": "Aula 2 — Tratamento de Exceções: try / catch vs TryParse",
                "dificuldade": "Média",
                "enunciado": "No Slide 8 da Aula 02 ('try / catch lida com falhas inesperadas'), qual é a diferença entre o papel do bloco `try`, o papel do bloco `catch (FormatException)` e a regra prática que define quando usar `TryParse` versus `try / catch`?",
                "codigo_c": "try\n{\n    int valor = int.Parse(texto!);\n    Console.WriteLine(valor);\n}\ncatch (FormatException)\n{\n    Console.WriteLine(\"O texto não era um número.\");\n}",
                "alternativas": [
                    "`try` executa o trecho que pode falhar e `catch` responde ao tipo específico de erro; a regra prática é usar `TryParse` para entrada esperada do usuário e `try/catch` para exceções que precisam de uma resposta controlada",
                    "`catch` é executado sempre, mesmo quando `int.Parse` funciona sem erro",
                    "Deve-se usar `int.Parse` sem `try/catch` para todas as entradas de usuário",
                    "`FormatException` ocorre apenas quando falta memória RAM no computador",
                    "`try/catch` substitui completamente o laço `while`",
                ],
                "correta_indice": 0,
                "explicacao": "Reproduzindo o Slide 8 da Aula 02: `try` executa o trecho que pode falhar; `catch` responde ao tipo específico de erro; e a Regra prática orienta usar `TryParse` para entrada esperada e `try/catch` para exceções inesperadas.",
                "fonte": "Prof. Antonio Izo Júnior — Slides Aula 02 (C# e .NET), Slide 8",
            },
            {
                "tema": "Aula 2 — Depuração na Prática: Breakpoint, Step Over e Inspeção",
                "dificuldade": "Fácil",
                "enunciado": "No Slide 9 da Aula 02 ('Depurar é observar o programa enquanto ele roda'), quais são as 3 etapas numeradas do processo de depuração e qual é a pergunta-chave que guia a investigação de um bug?",
                "alternativas": [
                    "01 Apagar o código, 02 Reiniciar o PC, 03 Reinstalar o .NET",
                    "01 Breakpoint (clicar na margem ao lado da linha para pausar ali), 02 Step over (avançar uma linha por vez acompanhando o fluxo) e 03 Inspecione (conferir valores como `opcao`, `Count` e condição do `while`) — Pergunta-chave: 'Qual valor eu esperava nesta linha — e qual valor existe de verdade?'",
                    "Depurar significa apenas ler o código impresso no papel sem executar o programa",
                    "Breakpoints servem para acelerar a velocidade de execução do programa em produção",
                    "Step over apaga a variável `opcao` da memória",
                ],
                "correta_indice": 1,
                "explicacao": "Conforme o Slide 9 da Aula 02: 01 Breakpoint (pausar na linha), 02 Step over (avançar linha a linha) e 03 Inspecione (conferir valores reais vs esperados: 'Qual valor eu esperava nesta linha — e qual valor existe de verdade?').",
                "fonte": "Prof. Antonio Izo Júnior — Slides Aula 02 (C# e .NET), Slide 9",
            },
            {
                "tema": "Aula 2 e 3 — Por que usamos tarefas.RemoveAt(indice - 1)?",
                "dificuldade": "Média",
                "enunciado": "Nos Slides 12 da Aula 02 e 13 da Aula 03, ao remover uma tarefa escolhida pelo usuário na lista numerada (`1. Estudar`, `2. Praticar`), validamos se o número está entre `1` e `tarefas.Count` e chamamos `tarefas.RemoveAt(numero - 1)`. Por que subtraímos `1` do número digitado?",
                "codigo_c": "// Confirme que o número está entre 1 e Count:\nif (numero >= 1 && numero <= tarefas.Count)\n{\n    tarefas.RemoveAt(numero - 1);\n}",
                "alternativas": [
                    "Porque `RemoveAt` sempre apaga dois itens de uma vez",
                    "Porque a pessoa vê a lista numerada começando na tarefa `1`, mas a `List<string>` guarda essa primeira tarefa no índice `0` (deslocamento de -1 entre a visão humana `1..Count` e o índice real `0..Count-1`)",
                    "Porque o índice `0` é reservado para o nome do programa",
                    "Porque em C# não é possível remover o último elemento de uma lista",
                    "Para diminuir o `Count` antes de chamar `RemoveAt`",
                ],
                "correta_indice": 1,
                "explicacao": "No quadro 'Por que - 1?' do Slide 12 (Aula 02): 'A pessoa vê a tarefa 1; a lista guarda essa tarefa no índice 0.' E no Slide 13 (Aula 03): 'Ao remover: confirme que o número está entre 1 e Count; use RemoveAt(numero - 1).'",
                "fonte": "Prof. Antonio Izo Júnior — Slides Aula 02 (Slide 12) e Aula 03 (Slide 13)",
            },
            {
                "tema": "Aula 3 — Conceito de Método: 1 Tarefa por Método, Definir vs Chamar",
                "dificuldade": "Fácil",
                "enunciado": "De acordo com os Slides 4 e 5 da Aula 03 ('1 tarefa por método' e 'Escrever o método não é o mesmo que executá-lo'), o que acontece se apenas definirmos `static void MostrarBoasVindas()` sem chamá-lo, e o que aparece no console se chamarmos `MostrarBoasVindas();` duas vezes?",
                "codigo_c": "static void MostrarBoasVindas()\n{\n    Console.WriteLine(\"Olá!\");\n}\n\nMostrarBoasVindas();\nMostrarBoasVindas();",
                "alternativas": [
                    "A definição sozinha já imprime `\"Olá!\"` uma vez; chamar duas vezes gera erro",
                    "A definição apenas ensina ao programa a ação (não imprime nada sozinha); já a chamada (`MostrarBoasVindas();`) pede para executar, fazendo com que `\"Olá!\"` apareça duas vezes no console quando chamado duas vezes",
                    "Um método `void` só pode ser chamado uma única vez em todo o programa",
                    "Os parênteses `()` são opcionais ao chamar um método em C#",
                    "Chamar o método duas vezes apaga a mensagem anterior da tela",
                ],
                "correta_indice": 1,
                "explicacao": "Conforme o Slide 5 da Aula 03: 'A. Definição: ensina ao programa a ação. B. Chamada: pede para executar; os parênteses e o ponto e vírgula importam.' Chamando duas vezes, a ação é executada duas vezes.",
                "fonte": "Prof. Antonio Izo Júnior — Slides Aula 03 (C# e .NET), Slides 4 e 5",
            },
            {
                "tema": "Aula 3 — Bilhete de Saída: Parâmetro vs Argumento",
                "dificuldade": "Média",
                "enunciado": "Nos Slides 6 e 14 da Aula 03 ('Parâmetros permitem variar a ação sem duplicar o método' e 'Bilhete de saída'), qual é a diferença exata entre **Parâmetro** e **Argumento** no código abaixo?",
                "codigo_c": "static void Saudar(string nome)\n{\n    Console.WriteLine($\"Olá, {nome}!\");\n}\n\nSaudar(\"Ana\");\nSaudar(\"Ravi\");",
                "alternativas": [
                    "`\"Ana\"` é o parâmetro e `string nome` é o argumento",
                    "O **parâmetro** é a variável de entrada declarada na definição do método (`string nome`), enquanto o **argumento** é o valor concreto enviado no momento da chamada (`\"Ana\"` e `\"Ravi\"`)",
                    "Parâmetro só existe em métodos que usam `return`, e argumento só existe em métodos `void`",
                    "`Saudar` é o argumento e `Console.WriteLine` é o parâmetro",
                    "Não existe diferença: ambos significam o tipo de retorno do método",
                ],
                "correta_indice": 1,
                "explicacao": "Exatamente como ensinado no diagrama do Slide 6 da Aula 03: `PARÂMETRO: string nome` -> `ARGUMENTO: \"Ana\"` -> `RESULTADO: Olá, Ana!`. 'O parâmetro é a entrada; o argumento é o valor enviado na chamada.'",
                "fonte": "Prof. Antonio Izo Júnior — Slides Aula 03 (C# e .NET), Slides 6 e 14",
            },
            {
                "tema": "Aula 3 — Valor de Retorno (return) e Combinação de Tipos",
                "dificuldade": "Fácil",
                "enunciado": "Analise o método `Somar` do Slide 7 da Aula 03. Qual é a função da palavra-chave `return`, o que indica o tipo `int` antes do nome `Somar` e qual valor é guardado na variável `total`?",
                "codigo_c": "static int Somar(int a, int b)\n{\n    return a + b;\n}\n\nint total = Somar(7, 5);\nConsole.WriteLine(total);",
                "alternativas": [
                    "`return` imprime o valor na tela, `int` indica que o método não devolve nada e `total` vale `0`",
                    "`return` entrega o resultado calculado (`a + b`) ao lugar que chamou o método; `int` indica o tipo do valor que será devolvido (que precisa combinar com o resultado); e `total` recebe `12`",
                    "`Somar(7, 5)` concatena os números e devolve `75`",
                    "O tipo `int` antes de `Somar` significa que o método só pode ser chamado 1 vez",
                    "`return` reinicia o método `Somar` em loop infinito",
                ],
                "correta_indice": 1,
                "explicacao": "Conforme o Slide 7 da Aula 03: '`return` entrega o resultado ao lugar que chamou o método. `int` indica o tipo do valor que será devolvido. O tipo precisa combinar com o resultado.' Assim, `Somar(7, 5)` devolve `12`.",
                "fonte": "Prof. Antonio Izo Júnior — Slides Aula 03 (C# e .NET), Slide 7",
            },
            {
                "tema": "Aula 3 — Escolha o Formato Certo: void vs tipo + return",
                "dificuldade": "Fácil",
                "enunciado": "No Slide 8 da Aula 03 ('O método faz uma ação ou responde com um valor?'), qual é a pergunta-guia para decidir entre declarar um método como `void` ou com `tipo + return`?",
                "alternativas": [
                    "Pergunta-guia: 'O método tem mais de 10 linhas?'",
                    "Pergunta-guia: 'Quem chamou precisa receber um resultado?' — Se for apenas uma ação sem resposta (como `MostrarMenu()`, imprimir tarefas), usa-se `void`; se for um cálculo ou validação com resposta (como `Somar(...)`), usa-se `tipo + return`",
                    "Usa-se `void` para cálculos matemáticos e `int + return` apenas para exibir menus",
                    "Todo método que recebe parâmetros é obrigado a ter `return`",
                    "Em C#, métodos `void` não podem conter `Console.WriteLine`",
                ],
                "correta_indice": 1,
                "explicacao": "No Slide 8 da Aula 03: AÇÃO · SEM RESPOSTA -> `void` (`static void MostrarMenu()`); CÁLCULO · COM RESPOSTA -> `tipo + return` (`static int Somar(...)`). Pergunta-guia: 'quem chamou precisa receber um resultado?'",
                "fonte": "Prof. Antonio Izo Júnior — Slides Aula 03 (C# e .NET), Slide 8",
            },
            {
                "tema": "Aula 3 — Escopo de Variáveis Locais e Responsabilidade",
                "dificuldade": "Média",
                "enunciado": "Observe o código do Slide 9 da Aula 03 ('Variáveis locais pertencem ao método onde foram criadas'). Por que o comentário diz `// quantidade não existe aqui` fora do método `ExibirQuantidade()`?",
                "codigo_c": "static void ExibirQuantidade()\n{\n    int quantidade = 3;\n    Console.WriteLine(quantidade);\n}\n\n// quantidade não existe aqui",
                "alternativas": [
                    "Porque variáveis do tipo `int` só existem se tiverem valor maior que 10",
                    "Porque `quantidade` é uma variável local criada dentro de `ExibirQuantidade()`, tendo seu escopo restrito àquele método; para compartilhar dados entre métodos, devemos enviá-los por parâmetros e devolver resultados com `return`",
                    "Porque faltou usar `double.Parse` na variável `quantidade`",
                    "Porque `Console.WriteLine(quantidade)` apaga a variável da memória após imprimir",
                    "Se mudarmos o nome de `quantidade` para `x`, ela passa a existir fora do método",
                ],
                "correta_indice": 1,
                "explicacao": "Conforme o Slide 9 da Aula 03: variáveis locais pertencem exclusivamente ao método onde foram criadas. A boa prática é dar a cada método uma responsabilidade pequena, enviar o que ele precisa por parâmetros e devolver resultado com `return`.",
                "fonte": "Prof. Antonio Izo Júnior — Slides Aula 03 (C# e .NET), Slide 9",
            },
            {
                "tema": "Aula 3 — Cláusula de Guarda (return; em void) e Modularização da Lista de Tarefas",
                "dificuldade": "Média",
                "enunciado": "No Slide 13 da Aula 03, o método `ListarTarefas` abaixo é do tipo `void`, mas possui um comando `return;` dentro do `if (tarefas.Count == 0)`. Qual é o efeito desse `return;` e como os itens são numerados no laço `for`?",
                "codigo_c": "static void ListarTarefas(List<string> tarefas)\n{\n    if (tarefas.Count == 0)\n    {\n        Console.WriteLine(\"Lista vazia\");\n        return;\n    }\n    for (int i = 0; i < tarefas.Count; i++)\n        Console.WriteLine($\"{i + 1}. {tarefas[i]}\");\n}",
                "alternativas": [
                    "O `return;` em um método `void` encerra o método imediatamente após avisar `\"Lista vazia\"` (evitando executar o `for` desnecessariamente), e o laço percorre `i` de `0` a `Count - 1` exibindo `${i + 1}. {tarefas[i]}` (`1. ...`, `2. ...`)",
                    "O `return;` causa erro de compilação porque a palavra `return` é proibida em métodos `void`",
                    "O `return;` fecha o programa inteiro e encerra o laço `while` do menu principal",
                    "O laço `for` começa em `i = 1` e ignora a primeira tarefa da lista",
                    "`tarefas.Count == 0` só é verdadeiro quando a lista tem 10 elementos",
                ],
                "correta_indice": 0,
                "explicacao": "Em métodos `void`, `return;` sem valor funciona como saída antecipada (*early return*): quando a lista está vazia, imprime o aviso e retorna o controle para o menu `while`. Se houver itens, o `for` exibe `1. tarefas[0]`, `2. tarefas[1]`, etc.",
                "fonte": "Prof. Antonio Izo Júnior — Slides Aula 03 (C# e .NET), Slides 11 a 13",
            },
        ],
        start=1,
    )
]


_CENARIOS_CODIGO_COMPLEMENTARES: dict[str, str] = {
    "ed1_q02": (
        "char   *cptr = (char *)   0x1000;  // sizeof(char)   = 1 byte  -> cptr++ vai para 0x1001\n"
        "int    *ptr  = (int *)    0x1000;  // sizeof(int)    = 4 bytes -> ptr++  vai para 0x1004\n"
        "double *dptr = (double *) 0x1000;  // sizeof(double) = 8 bytes -> dptr++ vai para 0x1008"
    ),
    "ed1_q03": (
        "int V[5] = {10, 20, 30, 40, 50};\n"
        "int *p1 = &V[0];\n"
        "int *p2 = &V[3];\n"
        "// Válidas: p1 = p2;  p1++;  *(p1 + 2);  if (p1 < p2)\n"
        "// INVÁLIDAS em C: p1 * p2;  p1 + p2;  p1 / p2;"
    ),
    "ed1_q06": (
        "// Caso 1 (Desperdício em alocação estática):\n"
        "char nome_grande[100] = \"Ana\"; // Usa 4 bytes ('A','n','a','\\0') e desperdiça 96 bytes!\n\n"
        "// Caso 2 (Estouro / Buffer Overflow em alocação estática):\n"
        "char nome_curto[10];\n"
        "// Gravar \"Alexandre Magno\" (16 bytes) invade memória vizinha!"
    ),
    "ed1_q12": (
        "float notas_aluno1[4] = {7.0f, 3.5f, 4.0f, 8.5f};\n"
        "int   pesos[4]        = {1,    2,    1,    2};    // Soma dos pesos = 6\n"
        "float soma = 0.0f;\n"
        "for (int j = 0; j < 4; j++) {\n"
        "    soma += notas_aluno1[j] * pesos[j];\n"
        "}\n"
        "float media_ponderada = soma / 6.0f;"
    ),
    "ed1_q15": (
        "// Entrada com chaves duplicadas (5a aparece antes de 5b):\n"
        "// [ 5a,  2,  5b,  3,  4,  1 ]\n"
        "//\n"
        "// Saída em Ordenação ESTÁVEL (preserva 5a antes de 5b):\n"
        "// [ 1,   2,  3,   4,  5a, 5b ]\n"
        "//\n"
        "// Saída possível em Ordenação INSTÁVEL (troca 5b antes de 5a):\n"
        "// [ 1,   2,  3,   4,  5b, 5a ]"
    ),
    "ed1_q20": (
        "// Comparativo de Complexidade Assintótica e Memória em C:\n"
        "// Merge Sort : Melhor = O(N log N) | Médio = O(N log N) | Pior = O(N log N) | Estável: SIM | Memória: O(N) malloc\n"
        "// Quick Sort : Melhor = O(N log N) | Médio = O(N log N) | Pior = O(N^2)     | Estável: NÃO | Memória: O(log N)\n"
        "// Insertion  : Melhor = O(N)       | Médio = O(N^2)     | Pior = O(N^2)     | Estável: SIM | Memória: O(1)"
    ),
    "rc1_q01": (
        "Endereço IPv4 (32 bits = 4 octetos de 8 bits):\n"
        "  192      .   168      .    1       .    1\n"
        "128+64     | 128+32+8   |    1       |    1\n"
        "11000000   . 10101000   . 00000001   . 00000001"
    ),
    "rc1_q02": (
        "Régua de Pesos Binários de 1 Octeto (8 bits):\n"
        "| Peso | 128 | 64 | 32 | 16 | 8 | 4 | 2 | 1 |\n"
        "|------|-----|----|----|----|---|---|---|---|\n"
        "| Oct1 |  1  | 0  | 0  | 0  | 0 | 0 | 1 | 0 | -> 10000010₂ = ?\n"
        "| Oct2 |  1  | 1  | 1  | 0  | 0 | 0 | 0 | 0 | -> 11100000₂ = ?"
    ),
    "rc1_q03": (
        "Endereço IPv4 : 192 . 168 .   1 .  10\n"
        "Máscara (/24) : 255 . 255 . 255 .   0\n"
        "-----------------------------------------\n"
        "Porção travada pelos bits 1 (255) -> Network ID (Rede)\n"
        "Porção livre pelos bits 0 (0)     -> Host ID (Dispositivo: 1 a 254)"
    ),
    "rc1_q04": (
        "[PC1: 192.168.1.5/24] ---> [Gateway Rede A: 192.168.1.1 (Roteador) Gateway Rede B: 192.168.2.1] ---> [PC2: 192.168.2.10/24]\n"
        "                                              |\n"
        "                                              +---> [Internet WAN: DNS 8.8.8.8]"
    ),
    "rc1_q05": (
        "Tabela de Classes IPv4 pelo 1º Octeto:\n"
        "Classe A:   0 a 127 | Máscara /8  (255.0.0.0)       | Privado: 10.0.0.0/8\n"
        "Classe B: 128 a 191 | Máscara /16 (255.255.0.0)     | Privado: 172.16.0.0 a 172.31.255.255\n"
        "Classe C: 192 a 223 | Máscara /24 (255.255.255.0)   | Privado: 192.168.0.0/16\n"
        "Classe D: 224 a 239 | Multicast                     | Classe E: 240 a 255 (Experimental)"
    ),
    "rc1_q06": (
        "Modos de Endereçamento e Conectividade IP:\n"
        "• Unicast    : 1 origem -> 1 destino único (PC1 -> PC2)\n"
        "• Broadcast  : 1 origem -> TODOS da mesma sub-rede (ex.: 192.168.1.255)\n"
        "• Multicast  : 1 origem -> Grupo de inscritos em endereço Classe D (224.0.0.0 a 239.255.255.255)\n"
        "• Multihomed : Equipamento com 2+ interfaces de rede conectadas a redes distintas"
    ),
    "rc1_q07": (
        "Comparativo de Agregação CIDR:\n"
        "Rede /24 : Máscara 255.255.255.0 (8 bits host) -> 2^8 - 2 = 254 hosts (192.168.1.1 a 192.168.1.254)\n"
        "Rede /23 : Máscara 255.255.254.0 (9 bits host) -> 2^9 - 2 = 510 hosts (192.168.0.1 a 192.168.1.254)"
    ),
    "rc1_q08": (
        "Análise do Prefixo CIDR /26:\n"
        "Bits em binário : 11111111.11111111.11111111.11000000\n"
        "Bits de Rede    : 26 bits '1' (8 + 8 + 8 + 2)\n"
        "Bits de Host (h): 32 - 26 = 6 bits '0'\n"
        "4º Octeto       : 128 + 64 = 192 -> Máscara 255.255.255.192"
    ),
    "rc1_q09": (
        "Cálculo de Engenharia Reversa para Máscara 255.255.255.192 (/26):\n"
        "1. Salto (Tamanho do bloco) = 256 - 192\n"
        "2. Sub-redes criadas no /24 = 256 / Salto  (ou 2^(26 - 24))\n"
        "3. Hosts válidos por sub-rede = Salto - 2"
    ),
    "rc1_q10": (
        "Cenário de Sub-rede /26 (Máscara 255.255.255.192 | Salto = 256 - 192 = 64):\n"
        "PC Existente : 192.168.0.20/26\n"
        "Candidatos   : A) 192.168.0.140 | B) 192.168.0.55 | C) 192.168.0.99 | D) 192.168.0.63 | E) 192.168.0.64"
    ),
    "rc1_q11": (
        "Análise de Bloco para o IP 192.168.10.130/26 (Máscara 255.255.255.192 | Salto = 64):\n"
        "Múltiplos do Salto 64 : .0  |  .64  |  .128  |  .192\n"
        "Posição do IP .130    : 128 <= 130 < 192 (3ª Sub-rede)"
    ),
    "rc1_q12": (
        "Cenário Classe B com Sub-rede no 3º Octeto:\n"
        "Endereço IP : 172 .  16 .  40 .  30\n"
        "Máscara /18 : 255 . 255 . 192 .   0   <-- Octeto Misto = 3º Octeto (192)\n"
        "Salto no 3º Octeto = 256 - 192 = 64   (Blocos: 172.16.0.0 | 172.16.64.0 | 172.16.128.0 | 172.16.192.0)"
    ),
    "rc1_q13": (
        "Verificação Rápida de Sub-redes (Paridade no Octeto Misto):\n"
        "Saltos possíveis (potências de 2) : 4, 8, 16, 32, 64, 128 (Todos PARES)\n"
        "• ID da Rede (Múltiplo do Salto)  : 0, 64, 128, 192 -> Sempre PAR\n"
        "• Broadcast (Próxima Rede - 1)    : 63, 127, 191, 255 -> Sempre ÍMPAR\n"
        "• Hosts Válidos                   : Total - 2 (Desconta Rede e Broadcast)"
    ),
    "rc1_q14": (
        "Comparativo de Prefixos CIDR no 4º Octeto:\n"
        "• /27 : h = 32 - 27 = 5 bits zero -> Salto = 2^5 = 32 -> Máscara = 256 - 32 = .224 -> Hosts = 32 - 2 = 30\n"
        "• /30 : h = 32 - 30 = 2 bits zero -> Salto = 2^2 = 4  -> Máscara = 256 - 4  = .252 -> Hosts = 4 - 2  = 2"
    ),
    "rc1_q15": (
        "Componentes do Atraso Nodal em Comutação de Pacotes:\n"
        "d_nodal = d_proc + d_fila + d_trans + d_prop\n"
        "Onde: L = tamanho do pacote (bits) | R = taxa do enlace (bps) | d = distância (m) | s = velocidade de propagação (m/s)"
    ),
    "rc1_q16": (
        "Encapsulamento Descendente (L7 -> L1):\n"
        "[L7 Aplicação : Mensagem] -> [L4 Transporte : Segmento (Portas)] -> [L3 Rede : Pacote (IP)] -> [L2 Enlace : Quadro (MAC + FCS)] -> [L1 Física : Bits]"
    ),
    "rc1_q17": (
        "Fluxo de Resolução DNS e Requisição HTTP:\n"
        "1. Cliente -> DNS (UDP Porta 53): Consulta Recursiva/Iterativa (Raiz '.' -> TLD '.com' -> Autoritativo)\n"
        "2. Cliente -> Servidor Web (TCP Porta 80/443): HTTP GET /index.html -> Status 200 OK | 301 | 404 | 500"
    ),
    "rc1_q18": (
        "Estabelecimento de Conexão TCP (Three-Way Handshake):\n"
        "1. Cliente  ---> [SYN, seq = x]               ---> Servidor\n"
        "2. Servidor ---> [SYN + ACK, seq = y, ack=x+1] ---> Cliente\n"
        "3. Cliente  ---> [ACK, seq = x+1, ack = y+1]   ---> Servidor"
    ),
    "rc1_q19": (
        "Descoberta de Endereço Físico na LAN (192.168.1.0/24):\n"
        "1. PC1 (192.168.1.10) envia ARP Request  -> Destino MAC: FF:FF:FF:FF:FF:FF (Broadcast)\n"
        "2. PC2 (192.168.1.20) envia ARP Reply    -> Destino MAC: MAC_DO_PC1 (Unicast)"
    ),
    "rc1_q20": (
        "Trajeto do Pacote entre Duas Redes via Roteador:\n"
        "[PC1: IP_A / MAC_A] ==(Quadro 1: MAC_A -> MAC_R1)==> [Roteador] ==(Quadro 2: MAC_R2 -> MAC_B)==> [PC2: IP_B / MAC_B]\n"
        "• Endereços IP Origem/Destino (L3) : Permanecem IP_A -> IP_B fim a fim\n"
        "• Endereços MAC Origem/Destino (L2): Mudam a cada enlace físico (salto)"
    ),
    "mlp3_q13": (
        "// Fluxo de Depuração Passo a Passo no Visual Studio / VS Code:\n"
        "// [01. Breakpoint] -> Pausar execução na linha suspeita\n"
        "// [02. Step Over ] -> Avançar 1 instrução por vez (F10)\n"
        "// [03. Inspecione] -> Comparar valor esperado vs valor real de 'opcao' e 'tarefas.Count'"
    ),
    "mlp3_q18": (
        "// Escolha do Formato do Método em C#:\n"
        "// 1. AÇÃO SEM RESPOSTA (void):\n"
        "static void MostrarMenu() { Console.WriteLine(\"1 - Iniciar\"); }\n\n"
        "// 2. CÁLCULO COM RESPOSTA (tipo + return):\n"
        "static int Somar(int a, int b) { return a + b; }"
    ),
}


def _limpar_referencias_externas_enunciado(texto: str) -> str:
    """Remove referências a slides, páginas ou figuras para tornar o enunciado 100% autossuficiente."""
    import re

    t = texto.strip()
    padroes = [
        r"^De acordo com o Tutorial da Aula \d+ \([^)]+\),\s*",
        r"^Analise as declarações abaixo retiradas da Figura \d+ do Tutorial Aula \d+\.\s*",
        r"^No trecho da Figura \d+ do Tutorial Aula \d+ reproduzido abaixo,\s*",
        r"\s*\(Tutorial Aula \d+,\s*p\.\s*\d+\)",
        r"\s*\(Figura \d+ do Tutorial Aula \d+\)",
        r"^Na Seção \d+ do Tutorial Aula \d+ \(Figura \d+\), o Prof\. [^ ]+ [^ ]+ [^ ]+ apresenta a classe `Pessoa` abaixo\.\s*",
        r"^Observe o código do Slide \d+ da Aula \d+\.\s*",
        r"^No Slide \d+ da Aula \d+ \([^)]+\), executamos o código abaixo\.\s*",
        r"^De acordo com o Slide \d+ da Aula \d+ \([^)]+\),\s*",
        r"^No Slide \d+ da Aula \d+ \([^)]+\),\s*",
        r"^Analise o código do Slide \d+ da Aula \d+\.\s*",
        r"^Nos Slides \d+ da Aula \d+ e \d+ da Aula \d+,\s*",
        r"^De acordo com os Slides \d+ e \d+ da Aula \d+ \([^)]+\),\s*",
        r"^Nos Slides \d+ e \d+ da Aula \d+ \([^)]+\),\s*",
        r"^Analise o método `Somar` do Slide \d+ da Aula \d+\.\s*",
        r"^Observe o código do Slide \d+ da Aula \d+ \([^)]+\)\.\s*",
        r"^No Slide \d+ da Aula \d+,\s*",
        r"^Nos slides de [^\(]+ \([^\)]+\),\s*",
        r"^Nos slides \d+ a \d+ (?:de [^,]+|da Aula \d+|\([^\)]+\)),\s*",
        r"^Nos slides [\d, a e]+ (?:de [^,]+|da Aula \d+),\s*",
        r"^De acordo com os slides [\d, a e]+ (?:da Aula \d+ \([^\)]+\)|de [^,]+|\([^\)]+\)),\s*",
        r"^Segundo os slides [\d, a e]+ da Aula \d+ \([^\)]+\),\s*",
        r"^No Desafio \d+ da Aula \d+ \([^\)]+\):\s*",
        r"^No slide \d+ da Aula \d+ \([^\)]+\),\s*",
        r"^Consultando a relação entre [^\(]+ \(Slide \d+ da Aula \d+\),\s*",
        r"^No exemplo do slide \d+,\s*",
        r"^No problema do slide \d+ de Matrizes,\s*",
        r"^Sobre `malloc\(\)` e `sizeof\(\)` da biblioteca `<stdlib\.h>` \(slides \d+ a \d+\),\s*",
        r"^Com base nos slides [\d, a e]+ (?:da Aula \d+|de Merge Sort e no comparativo de ordenação em C),\s*",
        r"\s*—\s*Aula \d+ slide \d+ e Aula \d+ slides \d+ a \d+",
    ]
    for p in padroes:
        t = re.sub(p, "", t, flags=re.IGNORECASE)

    t = t.strip()
    if t:
        t = t[0].upper() + t[1:]
    return t


def _construir_explicacao_completa(q: QuestaoSimulado, materia_id: str, codigo_efetivo: str) -> str:
    """
    Transforma a explicação da questão em uma resolução passo a passo profunda,
    com código comentado e análise das alternativas incorretas.
    """
    import re

    exp_limpa = q.explicacao.strip()
    exp_limpa = re.sub(
        r"^(?:Conforme|Segundo|Reproduzindo|Literalmente como explicado|Exatamente como (?:explicado|mostra|ensinado|listado|ilustrado)|Nos slides|No Slide|No quadro)[^:]*:\s*",
        "",
        exp_limpa,
        flags=re.IGNORECASE,
    ).strip()
    if exp_limpa:
        exp_limpa = exp_limpa[0].upper() + exp_limpa[1:]

    letras = ["A", "B", "C", "D", "E"]
    letra_correta = letras[q.correta_indice]
    texto_correta = q.alternativas[q.correta_indice]

    lang = "csharp" if materia_id == "modelos_linguagem_3" else ("c" if materia_id == "estruturas_de_dados_1" else "text")

    # Monta análise das alternativas incorretas para o aluno entender por que cada distraidor falha
    analise_incorretas: list[str] = []
    for idx, alt in enumerate(q.alternativas):
        if idx == q.correta_indice:
            continue
        analise_incorretas.append(
            f"- **Alternativa ({letras[idx]}) — Incorreta:** *{alt}* → Contradiz a regra técnica verificada no passo a passo acima."
        )

    bloco_codigo_res = ""
    if codigo_efetivo.strip():
        bloco_codigo_res = (
            f"\n\n### 2. Código e Rastreamento Passo a Passo\n"
            f"```{lang}\n"
            f"// Tópico: {q.tema}\n"
            f"{codigo_efetivo.strip()}\n\n"
            f"// -> Resultado / Conclusão Verificada (Alternativa {letra_correta}):\n"
            f"// {texto_correta[:140]}\n"
            f"```"
        )

    return (
        f"### 1. Resolução Detalhada do Professor\n"
        f"{exp_limpa}\n\n"
        f"- **Por que a Alternativa ({letra_correta}) é a correta:** {texto_correta}."
        f"{bloco_codigo_res}\n\n"
        f"### 3. Por que as demais alternativas estão incorretas?\n"
        + "\n".join(analise_incorretas)
    )


def obter_simulado_materia(materia_id: str) -> list[dict[str, Any]]:
    """Retorna as 20 questões de A a E da disciplina solicitada com enunciados autossuficientes e resolução completa."""
    if materia_id == "estruturas_de_dados_1":
        base = SIMULADO_ED1_C
    elif materia_id == "modelos_linguagem_3":
        base = SIMULADO_MLP3_CSHARP
    else:
        base = SIMULADO_RC1

    saida: list[dict[str, Any]] = []
    for q in base:
        d = q.model_dump()
        codigo_efetivo = d.get("codigo_c") or _CENARIOS_CODIGO_COMPLEMENTARES.get(q.id, "")
        d["tema"] = d["tema"].replace("Aula 1 — ", "").replace("Aula 2 — ", "").replace("Aula 3 — ", "").replace("Aula 5 — ", "").replace("Aula 6 — ", "").replace("Aula 2 e 3 — ", "").replace("Aula 5 e 6 — ", "")
        d["enunciado"] = _limpar_referencias_externas_enunciado(d["enunciado"])
        d["codigo_c"] = codigo_efetivo
        d["explicacao"] = _construir_explicacao_completa(q, materia_id, codigo_efetivo)
        saida.append(d)
    return saida

