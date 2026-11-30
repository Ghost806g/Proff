# Camada de Aplicação: HTTP, HTTPS e DNS

A camada de aplicação é onde vivem os programas voltados ao usuário (navegadores, APIs, clientes de e-mail), comunicando-se por **sockets**.

## DNS — Domain Name System

Humanos lembram de `wikipedia.org`, mas roteadores encaminham pacotes usando **endereços IP**. O DNS resolve essa tradução de forma hierárquica e distribuída (usando principalmente porta **53/UDP**):

1. **Resolver local** (cache do SO / roteador / provedor).
2. **Servidores Raiz (`.`)** → indicam o TLD (`.org`, `.com`, `.br`).
3. **Servidores TLD** → indicam o servidor autoritativo do domínio.
4. **Servidor Autoritativo** → devolve o registro final (`A` para IPv4, `AAAA` para IPv6, `CNAME` para apelido).

## HTTP e HTTPS

O **HTTP** opera no modelo **Cliente-Servidor** sobre TCP (porta **80**, ou **443** com criptografia TLS no **HTTPS**).

- **Métodos principais**: `GET` (ler), `POST` (criar/enviar), `PUT`/`PATCH` (atualizar), `DELETE` (remover).
- **Faixas de Status**: `2xx` sucesso (`200 OK`), `3xx` redirecionamento (`301`/`304`), `4xx` erro do cliente (`404 Not Found`), `5xx` erro do servidor (`500 Internal Server Error`).
- **HTTP/1.1** usa conexões persistentes (*Keep-Alive*); **HTTP/2** adiciona multiplexação de fluxos; **HTTP/3** roda sobre **QUIC (UDP)**.

