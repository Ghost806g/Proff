# Módulo 6 (Aula 6) — O Guia Visual Definitivo de Sub-redes IPv4 (Classes B e C, O Salto e As 3 Regras de Ouro)

_(Baseado nos slides da Aula 6 de Redes de Computadores I — Prof. Luiz Guilherme G. F. Spolador / MULTIVIX)_

## 1. Pesos Binários, Regra de Ouro da Máscara e Fórmulas de Capacidade

Para converter rapidamente qualquer octeto da máscara entre binário e decimal, somamos os pesos dos bits `1` da esquerda para a direita:

| Peso do Bit                        | 128 | 64  | 32  | 16  | 8   | 4   | 2   | 1   |
| ---------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- |
| Exemplo `130` (`10000010`)         | `1` | `0` | `0` | `0` | `0` | `0` | `1` | `0` |
| Exemplo `192` (`11000000` → `/26`) | `1` | `1` | `0` | `0` | `0` | `0` | `0` | `0` |
| Exemplo `224` (`11100000` → `/27`) | `1` | `1` | `1` | `0` | `0` | `0` | `0` | `0` |

- `10000010` = $128 + 2 = 130$ (usado em `192.168.10.130`).
- `11000000` = $128 + 64 = 192$ (`255.255.255.192` = `/26`).
- `11100000` = $128 + 64 + 32 = 224$ (`255.255.255.224` = `/27`).

> ⚠️ **Regra de Ouro da Máscara (Slide 12)**: _"Zeros não podem ficar no meio! Em uma máscara de sub-rede válida, ou é tudo `1` à esquerda ou tudo `0` à direita a partir do ponto de quebra."_

### Fórmulas Fundamentais de Diagnóstico (Slides 7, 9, 10 e 24)

1. **Bits de Host ($h$)**: $h = 32 - \text{prefixo}$ (ex.: para `/26`, $h = 32 - 26 = 6\text{ bits}$).
2. **Endereços Totais do Bloco (O Salto)**:
   $$\text{Total} = 2^h \quad \text{ou} \quad \text{Salto} = 256 - \text{Octeto Misto da Máscara}$$
3. **Hosts Utilizáveis (Válidos para Máquinas)**:
   $$\text{Hosts Válidos} = 2^h - 2 = \text{Salto} - 2 \quad (\text{exclui Rede e Broadcast})$$
4. **Quantidade de Sub-redes Geradas**:
   $$\text{Sub-redes} = 2^{(p_{\text{novo}} - p_{\text{original}})} = \frac{256}{\text{Salto}} \quad (\text{ex.: dividir } /24 \text{ em } /26 \implies 2^{26-24} = 2^2 = \frac{256}{64} = 4\text{ sub-redes})$$

---

## 2. Tabela de Consulta Rápida (`/24` até `/30` — Slide 8)

| CIDR      | Máscara Decimal   | Endereços Totais (Salto) | Hosts Utilizáveis ($\text{Total} - 2$) | Sub-redes em um `/24` |
| --------- | ----------------- | ------------------------ | -------------------------------------- | --------------------- |
| **`/24`** | `255.255.255.0`   | `256` (`1` no 3º octeto) | `254`                                  | `1`                   |
| **`/25`** | `255.255.255.128` | `128`                    | `126`                                  | `2`                   |
| **`/26`** | `255.255.255.192` | `64`                     | `62`                                   | `4`                   |
| **`/27`** | `255.255.255.224` | `32`                     | `30`                                   | `8`                   |
| **`/28`** | `255.255.255.240` | `16`                     | `14`                                   | `16`                  |
| **`/29`** | `255.255.255.248` | `8`                      | `6`                                    | `32`                  |
| **`/30`** | `255.255.255.252` | `4`                      | `2` (links ponto a ponto)              | `64`                  |

---

## 3. O Método dos 6 Passos e o Cenário Nível 1 (Classe C `/26` — Slides 10 a 15, 19 e 20)

### Os 6 Passos para Resolver Qualquer Questão (Slide 13):

1. **Máscara Decimal**: converter o CIDR (ex.: `/26` $\implies$ `255.255.255.192`).
2. **Octeto Misto**: identificar o octeto onde `1`s e `0`s se encontram (em `255.255.255.192`, é o **4º octeto = `192`**).
3. **O Salto (A Fórmula Mágica)**: $\text{Salto} = 256 - 192 = 64$.
4. **Criar as Redes**: somar o salto consecutivamente no octeto misto (`.0`, `.64`, `.128`, `.192`).
5. **Broadcast**: o último IP antes da próxima rede ($\text{Próxima Rede} - 1$: `.63`, `.127`, `.191`, `.255`).
6. **Intervalo Útil (Hosts)**: de $\text{Rede} + 1$ até $\text{Broadcast} - 1$.

### Tabela Completa de Roteamento — Salto de 64 (`/26`, Slide 15)

| Sub-rede        | Endereço de Rede (Bits de Host = 0) | Intervalo de Hosts Utilizáveis ($\text{Rede}+1$ até $\text{Broadcast}-1$) | Endereço de Broadcast ($\text{Próx. Rede}-1$) |
| --------------- | ----------------------------------- | ------------------------------------------------------------------------- | --------------------------------------------- |
| **1ª Sub-rede** | `192.168.0.0`                       | `192.168.0.1` até `192.168.0.62` _(contém `.20` e `.55`!)_                | `192.168.0.63`                                |
| **2ª Sub-rede** | `192.168.0.64`                      | `192.168.0.65` até `192.168.0.126` _(contém `.99`)_                       | `192.168.0.127`                               |
| **3ª Sub-rede** | `192.168.0.128`                     | `192.168.0.129` até `192.168.0.190` _(contém `.130` e `.140`)_            | `192.168.0.191`                               |
| **4ª Sub-rede** | `192.168.0.192`                     | `192.168.0.193` até `192.168.0.254`                                       | `192.168.0.255`                               |

- **Resolução do Desafio 1 (Slides 19–20)**: Um PC opera em **`192.168.0.20/26`**. Qual IP conectar na **mesma sub-rede sem roteador** entre `A) 192.168.0.140`, `B) 192.168.0.55` e `C) 192.168.0.99`?
  - **Gabarito: Letra B (`192.168.0.55`)**, pois `.20` pertence à 1ª sub-rede (`192.168.0.0`, hosts `.1` até `.62`). Os IPs `.99` (2ª sub-rede) e `.140` (3ª sub-rede) estão isolados e exigiriam roteador!

---

## 4. Cenário Nível 2 — Classe B com Variação no 3º Octeto (Slides 16, 17, 21 e 22)

**Situação**: Analisar o IP **`172.16.40.30`** com máscara **`255.255.192.0`** (`/18`):

1. **Intocáveis**: `172.16` (1º e 2º octetos são `255.255`, repetem em toda a tabela).
2. **Octeto Misto**: é o **3º octeto (`[192]`)**! A variação do salto acontece no **3º bloco**.
3. **4º Octeto (Preenchimento)**: como é `.0` na máscara, será **`0` na Rede** e **`255` no Broadcast**.
4. **O Salto no 3º Octeto**: $256 - 192 = 64$ (redes começam em `172.16.0.0`, `172.16.64.0`, `172.16.128.0`, `172.16.192.0`).

| Sub-rede Classe B (`/18`)    | Endereço de Rede | Intervalo de Hosts Utilizáveis                              | Endereço de Broadcast |
| ---------------------------- | ---------------- | ----------------------------------------------------------- | --------------------- |
| **1ª Sub-rede (`0..63`)**    | `172.16.0.0`     | `172.16.0.1` até `172.16.63.254` _(contém `172.16.40.30`!)_ | **`172.16.63.255`**   |
| **2ª Sub-rede (`64..127`)**  | `172.16.64.0`    | `172.16.64.1` até `172.16.127.254`                          | `172.16.127.255`      |
| **3ª Sub-rede (`128..191`)** | `172.16.128.0`   | `172.16.128.1` até `172.16.191.254`                         | `172.16.191.255`      |
| **4ª Sub-rede (`192..255`)** | `172.16.192.0`   | `172.16.192.1` até `172.16.255.254`                         | `172.16.255.255`      |

- **Resolução do Desafio 2 (Slides 21–22)**: Para enviar mensagem a todos os computadores **apenas da sub-rede de `172.16.40.30 / 255.255.192.0`**, qual é o Broadcast?
  - **Gabarito: Letra C (`172.16.63.255`)**! Como `40` no 3º octeto está entre `0` e `63`, ele cai no 1º bloco (`172.16.0.0`), cuja próxima rede é `172.16.64.0`. E o Broadcast é sempre $\text{Próxima Rede} - 1 = \texttt{172.16.63.255}$.

---

## 5. As 3 Regras de Ouro do Roteamento para Provas (Slide 18)

1. ⚖️ **Regra 1 — Não existe Sub-rede Ímpar**: na parte do IP que varia (octeto misto), o endereço de **Rede é sempre um número PAR** (`0, 64, 128, 192...`). Se uma alternativa de prova oferecer uma rede terminada em número ímpar, elimine na hora!
2. ⚖️ **Regra 2 — Não existe Broadcast Par**: o endereço de **Broadcast**, por ser sempre a próxima rede menos 1, é **sempre um número ÍMPAR** no octeto que varia (`63, 127, 191, 255`).
3. 🔒 **Regra 3 — Os 2 Intocáveis**: o primeiro IP do bloco (**Network ID**) e o último IP do bloco (**Broadcast**) **nunca podem ser atribuídos a computadores**. Eles dão nome à sub-rede e enviam mensagens em massa, respectivamente.
