# Modelo OSI, Pilha TCP/IP e Encapsulamento

Dividir uma rede em **camadas** permite evoluir protocolos independentemente sem quebrar o restante do sistema.

## Comparando Modelo OSI (7) e Pilha TCP/IP (5/4)

| Modelo OSI | Pilha TCP/IP | Exemplos / Responsabilidade | PDU |
|---|---|---|---|
| 7. Aplicação / 6. Apresentação / 5. Sessão | Aplicação | HTTP, DNS, SMTP, SSH | Mensagem / Dados |
| 4. Transporte | Transporte | TCP, UDP (processo a processo) | Segmento / Datagrama |
| 3. Rede | Rede (Internet) | IP, ICMP, Roteamento | Pacote / Datagrama |
| 2. Enlace de Dados | Enlace | Ethernet, Wi-Fi, ARP, Switches | Quadro (*Frame*) |
| 1. Física | Física | Cabos, fibra, ondas de rádio | Bits |

## Encapsulamento

Quando uma mensagem desce a pilha no transmissor, cada camada envolve a PDU superior com seu próprio **cabeçalho** (e no enlace, também um *trailer* de verificação de erros como CRC/FCS). No receptor, acontece o **desencapsulamento** inverso até entregar os dados limpos à aplicação.

- **Switch (Camada 2)**: inspeciona cabeçalho de Enlace (endereços MAC).
- **Roteador (Camada 3)**: inspeciona cabeçalho de Rede (endereços IP) para decidir o próximo salto.

