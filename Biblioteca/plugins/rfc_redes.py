from __future__ import annotations

from typing import TYPE_CHECKING, Any, Optional

import httpx

from Biblioteca.armazenamento import ArmazenamentoBiblioteca
from Biblioteca.base import DocumentoBiblioteca, FontePlugin, StatusPlugin

if TYPE_CHECKING:
    from Materias.carregador import Materia


RFCS_CURADAS_REDES: list[dict[str, Any]] = [
    {
        "id": "rfc:791-ipv4",
        "titulo": "RFC 791 — Internet Protocol (IPv4): Cabeçalho, Endereçamento 32 bits e Roteamento",
        "url": "https://datatracker.ietf.org/doc/html/rfc791",
        "resumo": "Especificação oficial do protocolo IPv4: endereços de 32 bits (4 octetos), TTL, fragmentação, Network ID vs Host ID e entrega melhor esforço (best-effort).",
        "conteudo": (
            "A RFC 791 define o Internet Protocol versão 4 (IPv4) na Camada de Rede (Camada 3 OSI). "
            "Cada endereço IPv4 possui exatamente 32 bits divididos em 4 octetos de 8 bits (0 a 255 em decimal-ponto). "
            "O cabeçalho IPv4 mínimo tem 20 bytes e carrega IP de Origem, IP de Destino, TTL (Time To Live, decrementado em cada roteador para evitar loops infinitos), Protocolo (6=TCP, 17=UDP, 1=ICMP) e Checksum. "
            "O IPv4 oferece serviço sem conexão e de melhor esforço (best-effort): o roteamento hop-by-hop encaminha pacotes usando a máscara e o Gateway Padrão quando o destino pertence a outra rede."
        ),
    },
    {
        "id": "rfc:4632-cidr-subredes",
        "titulo": "RFC 4632 & RFC 1918 — Roteamento CIDR, Super-redes (/23), Sub-redes (/26) e IPs Privados",
        "url": "https://datatracker.ietf.org/doc/html/rfc4632",
        "resumo": "Padrão oficial de Classless Inter-Domain Routing (CIDR), prefixos /8 a /30, agregação de super-redes e faixas privadas RFC 1918 (10/8, 172.16/12, 192.168/16).",
        "conteudo": (
            "A RFC 4632 substituiu as classes rígidas A, B e C pelo roteamento sem classe (CIDR), usando notação de prefixo `/n` (número de bits `1` na máscara de sub-rede). "
            "Com `h = 32 - n` bits de host, cada sub-rede possui exatamente `2^h - 2` endereços utilizáveis para hosts (reservando o primeiro endereço PAR para Identificação de Rede e o último ÍMPAR para Broadcast). "
            "O Salto Mágico em um octeto misto `M` é `256 - M` (ex.: `/26` -> máscara `.192` -> salto `64` -> sub-redes `.0`, `.64`, `.128`, `.192`). "
            "Uma super-rede `/23` (máscara `255.255.254.0`) agrega duas redes `/24`, fornecendo `2^9 - 2 = 510` hosts válidos. "
            "Já a RFC 1918 reserva as faixas privadas não roteáveis na Internet pública: `10.0.0.0/8`, `172.16.0.0/12` (`172.16.0.0` a `172.31.255.255`) e `192.168.0.0/16`."
        ),
    },
    {
        "id": "rfc:9293-tcp-e-768-udp",
        "titulo": "RFC 9293 (ex-793) & RFC 768 — Camada de Transporte: TCP (3-Way Handshake) vs UDP",
        "url": "https://datatracker.ietf.org/doc/html/rfc9293",
        "resumo": "Especificação oficial dos protocolos TCP (orientado à conexão, confiável, controle de fluxo/congestionamento) e UDP (sem conexão, cabeçalho de 8 bytes, baixa latência).",
        "conteudo": (
            "A RFC 9293 (atualização da clássica RFC 793) padroniza o TCP (Transmission Control Protocol): orientado à conexão, estabelecido via Three-Way Handshake (`SYN` -> `SYN-ACK` -> `ACK`), "
            "garante entrega ordenada e confiável usando números de sequência, ACKs, retransmissão por timeout, controle de fluxo (janela deslizante `rwnd`) e controle de congestionamento (`cwnd`). "
            "Em contraste, a RFC 768 define o UDP (User Datagram Protocol): sem conexão, cabeçalho minimalista de apenas 8 bytes (porta origem, porta destino, comprimento e checksum), "
            "ideal para tráfego sensível a atraso como DNS (porta 53), VoIP, streaming ao vivo e jogos online."
        ),
    },
    {
        "id": "rfc:9110-http-e-1035-dns",
        "titulo": "RFC 9110 & RFC 1035 — Camada de Aplicação: HTTP/HTTPS (Métodos e Status) e DNS Hierárquico",
        "url": "https://datatracker.ietf.org/doc/html/rfc9110",
        "resumo": "Semântica oficial do HTTP (GET, POST, PUT, DELETE; códigos 2xx, 3xx, 4xx, 5xx; stateless) e resolução de nomes DNS (Raiz -> TLD -> Autoritativo, registros A/AAAA/CNAME/MX).",
        "conteudo": (
            "A RFC 9110 define a semântica do protocolo HTTP na Camada de Aplicação (porta 80/TCP; HTTPS com TLS na 443/TCP): arquitetura Cliente-Servidor sem estado (*stateless*), métodos `GET`, `POST`, `PUT`, `DELETE` e famílias de status (`200 OK`, `301/302 Redirect`, `404 Not Found`, `500 Internal Server Error`). "
            "A RFC 1035 define o DNS (Domain Name System, porta 53/UDP para consultas padrão): traduz nomes legíveis (`www.multivix.edu.br`) em endereços IP através de uma árvore distribuída (Cache local -> Resolvedor Recursivo -> Servidor Raiz `.` -> Servidor TLD `.br`/`.com` -> Servidor Autoritativo), utilizando registros `A` (IPv4), `AAAA` (IPv6), `CNAME` (alias) e `MX` (e-mail)."
        ),
    },
    {
        "id": "rfc:826-arp-e-ethernet",
        "titulo": "RFC 826 — Camada de Enlace: Protocolo ARP, Endereçamento MAC (48 bits) e Switches L2",
        "url": "https://datatracker.ietf.org/doc/html/rfc826",
        "resumo": "Resolução de endereços IPv4 para endereços físicos MAC de 48 bits em redes Ethernet (ARP Request em Broadcast FF:FF:FF:FF:FF:FF -> ARP Reply em Unicast) e tabela CAM de Switches.",
        "conteudo": (
            "A RFC 826 padroniza o ARP (Address Resolution Protocol), ponte entre a Camada de Rede (IP de 32 bits) e a Camada de Enlace (MAC de 48 bits / 6 bytes em hexadecimal). "
            "Quando um host conhece o IP de destino na mesma LAN (ou o IP do Gateway Padrão para redes externas), mas não conhece o MAC, envia um quadro **ARP Request em Broadcast (`FF:FF:FF:FF:FF:FF`)**. "
            "Todos os hosts na LAN recebem, mas apenas o dono daquele IP responde com um **ARP Reply em Unicast** informando seu MAC, que é salvo na tabela ARP local. "
            "Switches L2 constroem automaticamente sua Tabela MAC (CAM) inspecionando o endereço **MAC de origem** de cada quadro recebido nas portas."
        ),
    },
]


class PluginRFCRedes(FontePlugin):
    """Referência técnica oficial IETF RFCs & Padrões TCP/IP para Redes de Computadores."""

    id = "ietf_rfcs"
    nome = "IETF RFCs & Padrões TCP/IP"
    offline_capaz = True

    DATATRACKER_URL = "https://datatracker.ietf.org/api/v1/doc/document/"
    HEADERS = {
        "User-Agent": "ProjetoProfessor/0.2 (Academic Networking Tutor)",
        "Accept": "application/json",
    }

    def __init__(self, armazenamento: ArmazenamentoBiblioteca) -> None:
        self.armazenamento = armazenamento

    def garantir_rfcs_curadas(self) -> int:
        inseridos = 0
        for item in RFCS_CURADAS_REDES:
            doc = DocumentoBiblioteca(
                id=item["id"],
                titulo=item["titulo"],
                conteudo=item["conteudo"],
                resumo=item["resumo"],
                fonte=self.id,
                url=item["url"],
                confianca=0.97,
                materia_id="redes_de_computadores_1",
                metadados={"padrao_ietf": True},
            )
            self.armazenamento.upsert_documento(doc)
            inseridos += 1
        return inseridos

    async def status(self) -> StatusPlugin:
        contagens = self.armazenamento.contar_por_fonte()
        total = contagens.get(self.id, 0)
        return StatusPlugin(
            id=self.id,
            nome=self.nome,
            ativo=True,
            disponivel=True,
            offline_capaz=True,
            total_documentos=total,
            detalhes=f"Especificações oficiais IETF/RFC ({total} documento(s) de IPv4, CIDR, TCP/UDP, HTTP/DNS e ARP).",
        )

    async def _buscar_datatracker(
        self, query: str, limite: int = 2
    ) -> list[DocumentoBiblioteca]:
        docs: list[DocumentoBiblioteca] = []
        try:
            async with httpx.AsyncClient(
                timeout=4.0, headers=self.HEADERS, follow_redirects=True
            ) as client:
                resp = await client.get(
                    self.DATATRACKER_URL,
                    params={
                        "type": "rfc",
                        "title__icontains": query[:40],
                        "limit": str(limite),
                        "format": "json",
                    },
                )
                if resp.status_code != 200:
                    return []
                objetos = resp.json().get("objects", [])
                for obj in objetos[:limite]:
                    nome_rfc = str(obj.get("name") or "").upper()
                    titulo = str(obj.get("title") or "").strip()
                    abstract = str(obj.get("abstract") or "").strip()
                    if not nome_rfc or not titulo:
                        continue
                    url = f"https://datatracker.ietf.org/doc/html/{nome_rfc.lower()}"
                    doc = DocumentoBiblioteca(
                        id=f"ietf:{nome_rfc.lower()}",
                        titulo=f"{nome_rfc} — {titulo} (IETF)",
                        conteudo=abstract or titulo,
                        resumo=(abstract[:260] if abstract else titulo),
                        fonte=self.id,
                        url=url,
                        confianca=0.95,
                        materia_id="redes_de_computadores_1",
                        metadados={"rfc": nome_rfc},
                    )
                    self.armazenamento.upsert_documento(doc)
                    docs.append(doc)
        except Exception:
            return []
        return docs

    async def buscar(
        self,
        query: str,
        materia_id: Optional[str] = None,
        limite: int = 3,
        materia: Optional["Materia"] = None,
    ) -> list[DocumentoBiblioteca]:
        if materia_id and materia_id != "redes_de_computadores_1":
            return []

        cache = self.armazenamento.buscar_hibrido(
            query=query,
            materia_id="redes_de_computadores_1",
            fontes=[self.id],
            limite=limite,
        )
        if cache:
            return [r.documento for r in cache]

        return await self._buscar_datatracker(query, limite=limite)

    async def sincronizar(self, materia: "Materia") -> int:
        if materia.id != "redes_de_computadores_1":
            return 0
        total = self.garantir_rfcs_curadas()
        for termo in ["IPv4", "CIDR", "Transmission Control Protocol", "Domain Names"]:
            extras = await self._buscar_datatracker(termo, limite=1)
            total += len(extras)
        return total

