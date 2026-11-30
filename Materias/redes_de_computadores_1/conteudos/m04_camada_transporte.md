# Camada de Transporte: TCP vs UDP e 3-Way Handshake

Enquanto a camada de rede entrega pacotes de **host para host**, a camada de transporte entrega dados de **processo para processo** usando **números de porta** (0 a 65535).

## TCP vs UDP

| Característica | TCP | UDP |
|---|---|---|
| Conexão | Orientado à conexão (3-Way Handshake) | Sem conexão (*connectionless*) |
| Confiabilidade | Garante entrega em ordem e sem perda | Melhor esforço (pode perder/reordenar) |
| Controle de fluxo e congestionamento | Sim (janela deslizante, AIMD) | Não |
| Cabeçalho mínimo | 20 bytes | 8 bytes |
| Usos típicos | Web (HTTP/HTTPS), SSH, e-mail, APIs | DNS, VoIP, streaming ao vivo, jogos online |

## Three-Way Handshake (Estabelecimento do TCP)

Antes de trocar dados, cliente e servidor sincronizam números de sequência iniciais:
1. Cliente → Servidor: **`SYN`** (`seq = x`).
2. Servidor → Cliente: **`SYN-ACK`** (`seq = y, ack = x + 1`).
3. Cliente → Servidor: **`ACK`** (`ack = y + 1`).

O encerramento gracioso usa **`FIN`** e **`ACK`**, garantindo que ambos os lados terminaram de enviar dados.

