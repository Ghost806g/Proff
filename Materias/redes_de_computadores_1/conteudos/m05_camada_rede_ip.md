# Módulo 5 (Aula 5) — Endereçamento IPv4, Máscara de Sub-rede, Gateway, Roteadores, Classes A–E e CIDR (/24 vs /23)

*(Baseado nos slides da Aula 5 de Redes de Computadores I — Prof. Luiz Guilherme G. F. Spolador / MULTIVIX)*

## 1. O que é o Endereçamento IPv4 (32 bits e Notação Decimal-Ponto)

Para que bilhões de dispositivos se comuniquem na Internet como uma única rede virtual, cada equipamento precisa de um endereço universal único: o **Endereço IP (Internet Protocol)**, coordenado globalmente pela **ICANN** (`https://www.icann.org/`).

- **Inteiro de 32 bits**: pense no IPv4 como uma sequência de **32 chaves binárias** ligadas (`1`) ou desligadas (`0`).
- **Total de combinações**: como cada uma das 32 posições aceita 2 valores (`0` ou `1`), existem:
  $$2^{32} \approx 4,3\text{ bilhões de endereços IPv4}$$
- **Notação Decimal-Ponto (*Dotted-Decimal*)**: como escrever 32 bits seguidos (`11000000101010000000000100000001`) é impraticável para humanos, dividimos os 32 bits em **4 grupos de 8 bits chamados octetos (ou bytes)** separados por ponto.
- Cada octeto varia de **`0` (`00000000`) a `255` (`11111111`)**, somando os pesos das posições dos bits da esquerda para a direita:

| Posição do Bit | 7 | 6 | 5 | 4 | 3 | 2 | 1 | 0 |
|---|---|---|---|---|---|---|---|---|
| **Valor em Decimal (Peso)** | **128** | **64** | **32** | **16** | **8** | **4** | **2** | **1** |

### Exemplos Clássicos de Conversão dos Slides (Slides 6 e 9)
- **`192.168.1.1`** em binário:
  - `192` = `128 + 64` $\implies$ `11000000`
  - `168` = `128 + 32 + 8` $\implies$ `10101000`
  - `1` = `00000001`
  - Resultado: **`11000000.10101000.00000001.00000001`**
- **`217.114.22.150`** em binário:
  - Octeto 1 (`217 = 128+64+16+8+1`): `11011001`
  - Octeto 2 (`114 = 64+32+16+2`): `01110010`
  - Octeto 3 (`22 = 16+4+2`): `00010110`
  - Octeto 4 (`150 = 128+16+4+2`): `10010110`

---

## 2. As Duas Partes de Todo Endereço IP e a Máscara de Sub-rede

Todo endereço IPv4 é dividido em duas partes (Slides 7 e 25–30):
1. **Identificador de Rede (*Network ID*)**: identifica a rede específica. Todos os dispositivos na mesma rede local compartilham o mesmo Network ID (*Analogia: o CEP / nome da Rua dos Computadores, Bairro da Tecnologia, Cidade da Rede*).
2. **Identificador de Host (*Host ID*)**: identifica um dispositivo único (PC, smartphone, impressora) dentro daquela rede (*Analogia: o número único da casa naquela rua*).

### Como a Máscara de Sub-rede Funciona ("O Filtro / Gabarito")
A **Máscara de Sub-rede** também é um número de **32 bits** configurado junto com o IP (manual ou via **DHCP**):
- **Todos os bits `1` (octeto `255`)** travam e correspondem à **porção de Rede (Network ID)**.
- **Todos os bits `0` (octeto `0`)** liberam e correspondem à **porção variável de Host (Host ID)**.

#### Exemplo Detalhado Octeto a Octeto (Slides 11 e 26–30)
- **Endereço IP**: `192.168.1.10` (`11000000.10101000.00000001.00001010`)
- **Máscara**: `255.255.255.0` (`11111111.11111111.11111111.00000000`)
  - **1º Octeto (`192` com máscara `255`)**: `255` trava o `192` como Rede.
  - **2º Octeto (`168` com máscara `255`)**: `255` trava o `168` como Rede (`192.168`).
  - **3º Octeto (`1` com máscara `255`)**: `255` trava o `1` como Rede → **ID da Rede = `192.168.1`**.
  - **4º Octeto (`10` com máscara `0`)**: o `0` indica a parte variável do **Host** (pode ir de **`1` a `254`** para identificar cada máquina na rede `192.168.1`).

> **Por que o computador precisa da Máscara? (Slide 12)**
> Para saber quem está na sua **"vizinhança" (mesma rede local)** e quem está fora! Se o IP de destino está na mesma rede, o PC envia o pacote **diretamente** na LAN. Se está fora, ele envia o pacote para o **Gateway Padrão**.

---

## 3. Gateway Padrão e Roteadores (Slides 14 a 18)

- **Gateway Padrão**: é o endereço IP do **roteador na sua rede local**, servindo como **porta de saída** para outras sub-redes e para a Internet.
  - **Exemplo do Slide 15 (Acesso ao Google)**:
    - Seu PC: `192.168.1.10` | Máscara: `255.255.255.0` | Gateway: `192.168.1.1`
    - Destino: Servidor DNS do Google **`8.8.8.8`**
    - Pela máscara `255.255.255.0`, seu PC percebe que `8.8.8.8` **não pertence** à rede `192.168.1.0`. Então ele entrega o pacote ao Gateway **`192.168.1.1`**, que o encaminha para a Internet.
- **Roteadores ("Só conversam com gente diferente")**:
  - O roteador conecta **redes lógicas diferentes** e mantém uma **tabela de roteamento** (o mapa de próximos saltos).
  - **Exemplo Prático do Slide 18 (Financeiro ↔ Vendas)**:
    - **Rede A (Financeiro)**: `192.168.1.0 / 255.255.255.0` (interface do roteador / Gateway: `192.168.1.1`)
    - **Rede B (Vendas)**: `192.168.2.0 / 255.255.255.0` (interface do roteador / Gateway: `192.168.2.1`)
    - Quando o PC `192.168.1.5` (Financeiro) quer falar com `192.168.2.10` (Vendas), ele vê pela máscara que o destino é de outra rede e envia ao seu Gateway `192.168.1.1`. O roteador consulta sua tabela de roteamento, vê que `192.168.2.0` está diretamente conectada na sua outra interface (`192.168.2.1`) e entrega o pacote a `192.168.2.10`.

---

## 4. Classes de Endereços IP (A, B, C, D, E), Faixas Privadas e Tipos de Envio (Slides 19 a 24)

Originalmente o IPv4 foi dividido em **Classes** determinadas pelo **1º octeto**:

| Classe | 1º Octeto | Máscara Padrão | Uso / Finalidade | Faixa de IP Privado (LAN) |
|---|---|---|---|---|
| **Classe A** | `0 – 127` (ex.: `10.0.0.1`) | `255.0.0.0` (`/8`) | Redes gigantescas | `10.0.0.0` a `10.255.255.255` |
| **Classe B** | `128 – 191` (ex.: `172.16.0.1`) | `255.255.0.0` (`/16`) | Redes de tamanho médio | `172.16.0.0` a `172.31.255.255` |
| **Classe C** | `192 – 223` (ex.: `192.168.1.1`) | `255.255.255.0` (`/24`) | Redes pequenas (254 hosts) | `192.168.0.0` a `192.168.255.255` |
| **Classe D** | `224 – 239` | — | Reservada para **Multicast** | — |
| **Classe E** | `240 – 255` | — | Reservada para **Uso Experimental** | — |

### Conceitos Importantes dos Slides 22 a 24:
- **Unicast**: comunicação ponto a ponto (`PC1 -> PC2`).
- **Broadcast**: envia para **todos** os dispositivos da mesma sub-rede (`PC envia ARP para 192.168.1.255`).
- **Multicast (Classe D)**: comunicação *"um para muitos"* — o pacote é entregue apenas ao grupo de hosts que "assinaram/escutam" aquele endereço (usado em **Streaming IPTV**, jogos online e atualizações de tabelas de roteamento).
- **Multihomed (Slide 23)**: dispositivo (servidor ou roteador) que possui **múltiplas interfaces/placas de rede** conectadas a redes diferentes (ex.: `192.168.1.100` na rede interna + link direto com outro provedor de Internet), usado para **redundância** ou **balanceamento de carga**.

---

## 5. CIDR e a Flexibilidade da Máscara `/23` (`255.255.254.0`) vs `/24` (Slides 31 a 40)

- **Por que o sistema de classes ficou obsoleto?** Era rígido e desperdiçava IPs: uma empresa que precisasse de **500 endereços** não cabia em uma Classe C (`254` hosts) e era forçada a receber uma Classe B (`65.534` hosts), desperdiçando mais de **65.000 endereços**!
- **CIDR (*Classless Inter-Domain Routing*) e VLSM**: aboliu as classes fixas e permite definir o tamanho da rede **bit a bit** usando a notação `/prefixo` (quantidade de bits `1` na máscara).

### Comparativo Oficial do Slide 39: Rede `/24` vs Super-rede `/23` (`255.255.254.0`)

Na máscara **`255.255.254.0`** (`11111111.11111111.11111110.00000000`), pegamos emprestado **1 bit** que seria do 3º octeto da rede e o entregamos para o host ($8 + 8 + 7 = 23\text{ bits de rede}$ e $9\text{ bits de host}$):

| Característica | Rede `/24` | Rede `/23` (Une duas `/24`) |
|---|---|---|
| **Máscara Decimal** | `255.255.255.0` | `255.255.254.0` |
| **Bits para Rede** | $24\text{ bits}$ | $23\text{ bits}$ ($8 + 8 + 7$) |
| **Bits para Host ($h$)** | $8\text{ bits}$ | $9\text{ bits}$ |
| **Nº de Hosts Utilizáveis** | $2^8 - 2 = 254\text{ hosts}$ | $2^9 - 2 = 510\text{ hosts}$ |
| **Exemplo de Bloco** | `192.168.1.0` a `192.168.1.255` | **Rede**: `192.168.0.0` · **Hosts**: `192.168.0.1` a `192.168.1.254` · **Broadcast**: `192.168.1.255` |
| **Analogia do Slide 39** | Uma única rua com 254 casas | Duas ruas vizinhas (`192.168.0.x` e `192.168.1.x`) unidas em um único condomínio de **510 casas** (onde `192.168.0.50` fala direto com `192.168.1.100` sem roteador!) |
