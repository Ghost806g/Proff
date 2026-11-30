# Fundamentos, Comutação de Pacotes e Atrasos

Na Internet moderna, uma mensagem não reserva um fio exclusivo do início ao fim. Ela é quebrada em pedaços menores chamados **pacotes**, enviados de forma independente pelos roteadores do núcleo da rede.

## Comutação de Pacotes vs Comutação de Circuitos

- **Comutação de Circuitos** (telefonia tradicional): reserva recursos dedicados para a chamada inteira. Garante taxa constante, mas desperdiça banda nos momentos de silêncio.
- **Comutação de Pacotes** (Internet): compartilha o enlace sob demanda (*multiplexação estatística*). Usa melhor a capacidade da rede, mas pode formar filas em picos de tráfego.

## Os 4 Componentes do Atraso em Cada Salto

O atraso total em um roteador é dado por:

$$d_{\text{nó}} = d_{\text{proc}} + d_{\text{fila}} + d_{\text{trans}} + d_{\text{prop}}$$

1. **Processamento ($d_{\text{proc}}$)**: verificar cabeçalho e erros de bits (microssegundos).
2. **Fila ($d_{\text{fila}}$)**: tempo aguardando outros pacotes saírem pela porta (variável conforme o congestionamento).
3. **Transmissão ($d_{\text{trans}} = \frac{L}{R}$)**: tempo para colocar os $L$ bits do pacote no enlace de taxa $R$ bps.
4. **Propagação ($d_{\text{prop}} = \frac{d}{s}$)**: tempo para o sinal físico percorrer a distância $d$ na velocidade $s$ ($\approx 2 \times 10^8\text{ m/s}$ na fibra óptica).

