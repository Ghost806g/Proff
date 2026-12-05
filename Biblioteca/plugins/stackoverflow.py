from __future__ import annotations

import html
from typing import TYPE_CHECKING, Any, Optional

import httpx

from Biblioteca.armazenamento import ArmazenamentoBiblioteca
from Biblioteca.base import DocumentoBiblioteca, FontePlugin, StatusPlugin

if TYPE_CHECKING:
    from Materias.carregador import Materia


DUVIDAS_CURADAS_SO: list[dict[str, Any]] = [
    {
        "id": "so:c-segfault-ponteiros-memory-leak",
        "titulo": "Stack Overflow Curado — Erros Clássicos em C: Segmentation Fault, Dangling Pointer e Memory Leak",
        "url": "https://stackoverflow.com/questions/tagged/c+pointers",
        "materia_id": "estruturas_de_dados_1",
        "resumo": "Soluções práticas para os erros mais frequentes de ponteiros e alocação dinâmica em C: desreferenciar NULL, esquecer & no swap, usar *ptr.campo sem parênteses e vazar memória em loops.",
        "conteudo": (
            "Erros mais frequentes em provas e laboratórios de C: "
            "1) **Segmentation Fault ao desreferenciar ponteiro não inicializado ou NULL**: sempre inicialize `int *p = NULL;` e verifique `if (p != NULL)` após `malloc/calloc/realloc`. "
            "2) **`*ptr_aluno.matricula` não compila**: o operador `.` tem precedência maior que `*`; use `ptr_aluno->matricula` ou `(*ptr_aluno).matricula`. "
            "3) **Swap não altera variáveis na main**: sem ponteiros (`void swap(int a, int b)`), C cria cópias locais; passe `&n1, &n2` para `int *a, int *b`. "
            "4) **Memory Leak em realloc**: fazer `p = realloc(p, novo_tam)` diretamente perde o endereço antigo se `realloc` retornar `NULL`; salve primeiro em `tmp = realloc(p, novo_tam)` e só reatribua se `tmp != NULL`."
        ),
    },
    {
        "id": "so:redes-subredes-gateway-mascara",
        "titulo": "Stack Overflow / Network Engineering — Diagnóstico Prático: Por que dois IPs na mesma rede não se falam?",
        "url": "https://networkengineering.stackexchange.com/questions/tagged/subnet",
        "materia_id": "redes_de_computadores_1",
        "resumo": "Checklist prático de engenharia de redes: verificar se origem e destino estão na mesma sub-rede (AND bit a bit com a máscara), regra do Gateway Padrão e armadilhas de broadcast/rede.",
        "conteudo": (
            "Checklist rápido de diagnóstico em questões práticas de sub-redes IPv4: "
            "1) **Mesma sub-rede vs Rede diferente**: calcule o bloco do IP usando o Salto (`256 - octeto_misto`). Ex.: em `/26` (salto 64), `192.168.0.20` e `192.168.0.55` caem no mesmo bloco `.0` a `.63` -> falam direto via Switch L2 (ARP). Já `.20` e `.70` estão em blocos distintos -> pacote vai para o Gateway Padrão (Roteador). "
            "2) **Endereços proibidos para hosts**: nunca atribua o endereço de Rede (sempre PAR) nem o de Broadcast (sempre ÍMPAR) a uma placa de rede. "
            "3) **Classes B e C com octeto misto**: em Classe B `/18` (`255.255.192.0`), o salto de `64` acontece no **3º octeto**, e o 4º octeto vai de `.0` (Rede) até `.255` (Broadcast), ex.: `172.16.40.30/18` tem Rede `172.16.0.0` e Broadcast `172.16.63.255`."
        ),
    },
    {
        "id": "so:csharp-null-reference-index-out-of-range",
        "titulo": "Stack Overflow Curado — Erros Comuns em C#/.NET: FormatException, ArgumentOutOfRangeException e Nullability",
        "url": "https://stackoverflow.com/questions/tagged/c%23+.net",
        "materia_id": "modelos_linguagem_3",
        "resumo": "Como evitar os 3 erros clássicos de iniciantes em C#/.NET: FormatException no int.Parse, ArgumentOutOfRangeException no List.RemoveAt e aviso CS8600 no Console.ReadLine().",
        "conteudo": (
            "Os 3 erros mais comuns em projetos console C# (.NET 8/10): "
            "1) **Aviso CS8600 (`Console.ReadLine()` pode retornar nulo)**: resolva com operador de coalescência nula `string nome = Console.ReadLine() ?? \"\";`. "
            "2) **`FormatException` ao digitar texto em vez de número**: troque `int.Parse(...)` por `if (int.TryParse(entrada, out int numero))` ou capture com `try { ... } catch (FormatException)`. "
            "3) **`ArgumentOutOfRangeException` em `List<T>.RemoveAt`**: listas em C# são base zero (`0` até `Count - 1`). Se o menu mostra tarefas de `1` a `Count`, valide `numero >= 1 && numero <= lista.Count` e remova `lista.RemoveAt(numero - 1)`."
        ),
    },
]

TAGS_POR_MATERIA: dict[str, str] = {
    "estruturas_de_dados_1": "c",
    "modelos_linguagem_3": "c#",
    "redes_de_computadores_1": "networking",
}


class PluginStackOverflow(FontePlugin):
    """Consulta perguntas aceitas e mais votadas do Stack Overflow (API Stack Exchange v2.3)."""

    id = "stackoverflow"
    nome = "Stack Overflow Curado (Depuração & Prática)"
    offline_capaz = True

    API_URL = "https://api.stackexchange.com/2.3/search/advanced"
    HEADERS = {
        "User-Agent": "ProjetoProfessor/0.2 (Academic Tutor)",
        "Accept": "application/json",
    }

    def __init__(self, armazenamento: ArmazenamentoBiblioteca) -> None:
        self.armazenamento = armazenamento

    def garantir_guias_curados(self) -> int:
        inseridos = 0
        for item in DUVIDAS_CURADAS_SO:
            doc = DocumentoBiblioteca(
                id=item["id"],
                titulo=item["titulo"],
                conteudo=item["conteudo"],
                resumo=item["resumo"],
                fonte=self.id,
                url=item["url"],
                confianca=0.90,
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
            detalhes=f"Stack Exchange API v2.3 + Guias de depuração ({total} registro(s) em cache local).",
        )

    async def _buscar_api_online(
        self,
        query: str,
        materia_id: Optional[str],
        limite: int = 2,
    ) -> list[DocumentoBiblioteca]:
        docs: list[DocumentoBiblioteca] = []
        tag = TAGS_POR_MATERIA.get(materia_id or "", "")
        params: dict[str, str] = {
            "order": "desc",
            "sort": "votes",
            "q": query[:80],
            "accepted": "True",
            "site": "stackoverflow",
            "pagesize": str(limite),
        }
        if tag:
            params["tagged"] = tag

        try:
            async with httpx.AsyncClient(
                timeout=4.0, headers=self.HEADERS, follow_redirects=True
            ) as client:
                resp = await client.get(self.API_URL, params=params)
                if resp.status_code != 200:
                    return []
                for item in resp.json().get("items", [])[:limite]:
                    qid = item.get("question_id")
                    titulo = html.unescape(str(item.get("title") or "")).strip()
                    link = str(item.get("link") or "").strip()
                    tags = ", ".join(item.get("tags", [])[:5])
                    score = item.get("score", 0)
                    if not qid or not titulo:
                        continue
                    conteudo = (
                        f"Discussão verificada no Stack Overflow (votos: {score}, tags: {tags}): {titulo}. "
                        f"Possui resposta aceita pela comunidade técnica. Consulte o link oficial para código de exemplo."
                    )
                    doc = DocumentoBiblioteca(
                        id=f"so:{qid}",
                        titulo=f"{titulo} (Stack Overflow)",
                        conteudo=conteudo,
                        resumo=f"Pergunta com resposta aceita ({score} votos) — tags: {tags}",
                        fonte=self.id,
                        url=link,
                        confianca=0.86,
                        materia_id=materia_id,
                        metadados={"question_id": qid, "score": score},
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
        limite: int = 2,
        materia: Optional["Materia"] = None,
    ) -> list[DocumentoBiblioteca]:
        cache = self.armazenamento.buscar_hibrido(
            query=query,
            materia_id=materia_id,
            fontes=[self.id],
            limite=limite,
        )
        if cache:
            return [r.documento for r in cache]
        return await self._buscar_api_online(query, materia_id, limite=limite)

    async def sincronizar(self, materia: "Materia") -> int:
        total = self.garantir_guias_curados()
        consultas_por_materia = {
            "estruturas_de_dados_1": ["pointers malloc free C", "quicksort mergesort C"],
            "modelos_linguagem_3": ["List RemoveAt TryParse C#", "classes properties C#"],
            "redes_de_computadores_1": ["IPv4 subnetting CIDR", "TCP three way handshake"],
        }
        for q in consultas_por_materia.get(materia.id, []):
            extras = await self._buscar_api_online(q, materia.id, limite=2)
            total += len(extras)
        return total

