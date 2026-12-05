from __future__ import annotations

from typing import TYPE_CHECKING, Any, Optional
from urllib.parse import quote

import httpx

from Biblioteca.armazenamento import ArmazenamentoBiblioteca
from Biblioteca.base import DocumentoBiblioteca, FontePlugin, StatusPlugin

if TYPE_CHECKING:
    from Materias.carregador import Materia


GUIAS_CURADOS_C_ISO: list[dict[str, Any]] = [
    {
        "id": "wikibooks:c-ponteiros-memoria",
        "titulo": "Referência C ISO & Wikibooks — Ponteiros, Aritmética de Endereços e Passagem por Referência",
        "url": "https://pt.wikibooks.org/wiki/Programar_em_C/Ponteiros",
        "materia_id": "estruturas_de_dados_1",
        "resumo": "Guia completo de operadores & e *, sizeof(tipo) na aritmética ptr++, ponteiros para vetores/matrizes/structs (->), dupla indireção (**) e regras de operações válidas/inválidas.",
        "conteudo": (
            "Na linguagem C (padrão ISO C99/C11), todo objeto na memória possui um endereço acessível pelo operador `&` e um conteúdo acessível pelo operador de indireção `*`. "
            "A aritmética de ponteiros é escalada pelo tamanho do tipo apontado: `ptr + k` soma `k * sizeof(*ptr)` bytes ao endereço (`char*` = 1 byte, `int*` = 4 bytes, `double*` = 8 bytes). "
            "Operações válidas: atribuição (`p1 = p2`), soma/subtração com inteiro (`p++`, `p + i`), subtração entre ponteiros do mesmo array (`p2 - p1` retorna distância em elementos) e comparações (`==`, `!=`, `<`, `>`). "
            "Operações PROIBIDAS: somar dois ponteiros (`p1 + p2`), multiplicar (`p1 * p2`) ou dividir (`p1 / p2`) ponteiros. "
            "Em funções, C passa sempre argumentos por valor; para modificar a variável do chamador (como em `swap_correto`), passa-se o endereço `&x` para um parâmetro `int *px`."
        ),
    },
    {
        "id": "wikibooks:c-stdlib-alocacao-dinamica",
        "titulo": "Referência C ISO (<stdlib.h>) — Gerenciamento de Heap: malloc, calloc, realloc, free e sizeof",
        "url": "https://pt.wikibooks.org/wiki/Programar_em_C/Aloca%C3%A7%C3%A3o_din%C3%A2mica_de_mem%C3%B3ria",
        "materia_id": "estruturas_de_dados_1",
        "resumo": "Manual de referência da Heap em C: diferença entre Stack (estática) e Heap (dinâmica), prevenção de Buffer Overflow, Memory Leak, Dangling Pointer e boas práticas com realloc.",
        "conteudo": (
            "A biblioteca padrão `<stdlib.h>` provê quatro funções essenciais para gerenciar memória na Heap em tempo de execução: "
            "1) `void *malloc(size_t bytes)`: aloca um bloco bruto não inicializado (contém lixo de memória) e retorna `NULL` se faltar RAM; "
            "2) `void *calloc(size_t qtd, size_t tam)`: aloca `qtd * tam` bytes e zera todos os bits (evita lixo de memória); "
            "3) `void *realloc(void *ptr, size_t novo_tam)`: redimensiona um bloco existente preservando seu conteúdo — pode realocar em outro endereço caso não haja espaço contíguo, exigindo reatribuição segura via ponteiro temporário; "
            "4) `void free(void *ptr)`: devolve o bloco ao sistema operacional (sempre atribua `ptr = NULL;` após `free` para evitar ponteiro pendente / dangling pointer). "
            "Sempre use `sizeof(tipo)` para garantir portabilidade entre arquiteturas 32/64 bits."
        ),
    },
    {
        "id": "wikibooks:c-algoritmos-ordenacao-bigo",
        "titulo": "Wikibooks & Algoritmos em C — Análise Big-O, Estabilidade e Comparativo dos 5 Métodos de Ordenação",
        "url": "https://pt.wikibooks.org/wiki/Algoritmos_e_Estruturas_de_Dados/Ordena%C3%A7%C3%A3o",
        "materia_id": "estruturas_de_dados_1",
        "resumo": "Comparação teórica e prática de Bubble Sort, Selection Sort, Insertion Sort, Merge Sort e Quick Sort em C: melhor/médio/pior caso, estabilidade, memória extra e casos de uso.",
        "conteudo": (
            "Os 5 algoritmos clássicos de ordenação interna em C dividem-se em básicos quadráticos e sofisticados por Divisão e Conquista: "
            "- **Bubble Sort**: estável, in-place O(1), melhor caso O(N) com flag de parada (`continua == 0`), médio e pior O(N^2). "
            "- **Selection Sort**: não-estável, in-place O(1), sempre O(N^2) em todos os casos (independe da ordem inicial), porém faz no máximo N-1 trocas e supera o Bubble Sort na prática. "
            "- **Insertion Sort**: estável, in-place O(1), **online** (ordena dados em tempo real), melhor caso O(N), pior caso O(N^2); é o mais rápido para vetores pequenos ou quase ordenados (superando até o Quick Sort!). "
            "- **Merge Sort**: estável, recursivo, garante **O(N log N) em TODOS os casos** (realiza ~39% menos comparações no pior caso que o Quick Sort no caso médio), mas requer memória auxiliar O(N) com `malloc/free`. "
            "- **Quick Sort**: não-estável, in-place (pilha O(log N)), melhor e médio O(N log N), pior caso **O(N^2)** no particionamento desbalanceado (N-1 e 0 elementos, que ocorre em arrays já ordenados com `pivo = V[inicio]`), sendo a melhor escolha prática para grandes volumes desordenados."
        ),
    },
]


class PluginWikibooksC(FontePlugin):
    """Consulta o Wikibooks PT-BR e Referência C Padrão ISO com cache local SQLite."""

    id = "wikibooks_c"
    nome = "Wikibooks PT-BR & Referência C ISO"
    offline_capaz = True

    API_URL = "https://pt.wikibooks.org/w/api.php"
    HEADERS = {
        "User-Agent": "ProjetoProfessor/0.2 (Academic C & CS Tutor; pt-BR)",
        "Accept": "application/json",
    }

    def __init__(self, armazenamento: ArmazenamentoBiblioteca) -> None:
        self.armazenamento = armazenamento

    def garantir_guias_curados(self) -> int:
        inseridos = 0
        for item in GUIAS_CURADOS_C_ISO:
            doc = DocumentoBiblioteca(
                id=item["id"],
                titulo=item["titulo"],
                conteudo=item["conteudo"],
                resumo=item["resumo"],
                fonte=self.id,
                url=item["url"],
                confianca=0.95,
                materia_id=item["materia_id"],
                metadados={"curado": True},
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
            detalhes=f"Livros abertos Wikibooks PT-BR + Referência ISO C ({total} capítulo(s) em cache local).",
        )

    async def _baixar_capitulo(
        self, client: httpx.AsyncClient, titulo: str, materia_id: Optional[str]
    ) -> Optional[DocumentoBiblioteca]:
        resp = await client.get(
            self.API_URL,
            params={
                "action": "query",
                "prop": "extracts",
                "explaintext": "1",
                "exchars": "3800",
                "redirects": "1",
                "titles": titulo,
                "format": "json",
                "utf8": "1",
            },
        )
        if resp.status_code != 200:
            return None
        pages = resp.json().get("query", {}).get("pages", {})
        for page_id, page in pages.items():
            if str(page_id) == "-1" or not page.get("extract"):
                continue
            titulo_final = str(page.get("title") or titulo)
            texto = str(page["extract"]).strip()
            resumo = texto[:260].rsplit(" ", 1)[0] if len(texto) > 260 else texto
            url = f"https://pt.wikibooks.org/wiki/{quote(titulo_final.replace(' ', '_'))}"
            doc = DocumentoBiblioteca(
                id=f"wikibooks:{titulo_final}",
                titulo=f"{titulo_final} (Wikibooks PT-BR)",
                conteudo=texto,
                resumo=resumo,
                fonte=self.id,
                url=url,
                confianca=0.91,
                materia_id=materia_id,
                metadados={"pageid": page_id},
            )
            self.armazenamento.upsert_documento(doc)
            return doc
        return None

    async def buscar(
        self,
        query: str,
        materia_id: Optional[str] = None,
        limite: int = 3,
        materia: Optional["Materia"] = None,
    ) -> list[DocumentoBiblioteca]:
        docs: list[DocumentoBiblioteca] = []
        try:
            async with httpx.AsyncClient(
                timeout=3.5, headers=self.HEADERS, follow_redirects=True
            ) as client:
                resp = await client.get(
                    self.API_URL,
                    params={
                        "action": "query",
                        "list": "search",
                        "srsearch": query,
                        "srlimit": str(limite),
                        "format": "json",
                        "utf8": "1",
                    },
                )
                if resp.status_code == 200:
                    for item in resp.json().get("query", {}).get("search", [])[:limite]:
                        titulo = item.get("title")
                        if not titulo:
                            continue
                        doc = await self._baixar_capitulo(client, titulo, materia_id)
                        if doc:
                            docs.append(doc)
        except Exception:
            pass

        if docs:
            return docs[:limite]

        cache = self.armazenamento.buscar_hibrido(
            query=query,
            materia_id=materia_id,
            fontes=[self.id],
            limite=limite,
        )
        return [r.documento for r in cache]

    async def sincronizar(self, materia: "Materia") -> int:
        total = 0
        if materia.id == "estruturas_de_dados_1":
            total += self.garantir_guias_curados()
            capitulos = [
                "Programar em C/Ponteiros",
                "Programar em C/Alocação dinâmica de memória",
                "Programar em C/Matrizes",
                "Programar em C/Recursividade",
                "Algoritmos e Estruturas de Dados/Ordenação",
            ]
        elif materia.id == "redes_de_computadores_1":
            capitulos = [
                "Redes de computadores/Modelo OSI",
                "Redes de computadores/TCP/IP",
            ]
        else:
            capitulos = [
                "Programar em C Sharp",
            ]

        try:
            async with httpx.AsyncClient(
                timeout=5.0, headers=self.HEADERS, follow_redirects=True
            ) as client:
                for cap in capitulos:
                    doc = await self._baixar_capitulo(client, cap, materia.id)
                    if doc:
                        total += 1
        except Exception:
            pass
        return total

