from __future__ import annotations

from typing import TYPE_CHECKING, Any, Optional

import httpx

from Biblioteca.armazenamento import ArmazenamentoBiblioteca
from Biblioteca.base import DocumentoBiblioteca, FontePlugin, StatusPlugin

if TYPE_CHECKING:
    from Materias.carregador import Materia


GUIAS_CURADOS_DOTNET: list[dict[str, Any]] = [
    {
        "id": "mslearn:dotnet-cli-fundamentos",
        "titulo": "Microsoft Learn — Plataforma .NET, SDK e CLI dotnet (C#)",
        "url": "https://learn.microsoft.com/pt-br/dotnet/core/tools/",
        "materia_id": "modelos_linguagem_3",
        "resumo": "Referência oficial dos comandos dotnet --version, dotnet new console, dotnet build e dotnet run, estrutura de .csproj e tipos primitivos em C#.",
        "conteudo": (
            "A plataforma .NET fornece o SDK (ferramentas de compilação e CLI) e o Runtime CLR (execução gerenciada com Garbage Collector). "
            "Comandos fundamentais da CLI dotnet: `dotnet --version` verifica o SDK instalado; `dotnet new console -n MeuApp` cria um projeto console com `Program.cs` e `MeuApp.csproj`; "
            "`dotnet build` compila para Intermediate Language (IL); `dotnet run` compila e executa o aplicativo. "
            "Tipos primitivos mais usados em C#: `string` (texto imutável entre aspas duplas), `int` (inteiro de 32 bits), `double` (ponto flutuante de 64 bits) e `bool` (`true`/`false`). "
            "A convenção oficial da Microsoft define `camelCase` para variáveis locais e parâmetros (`notaFinal`, `mediaAluno`) e `PascalCase` para classes, métodos e propriedades (`CalcularMedia`, `Console.WriteLine`)."
        ),
    },
    {
        "id": "mslearn:csharp-io-interpolacao-decisoes",
        "titulo": "Microsoft Learn — Entrada/Saída, Operador ??, Interpolação $\"\" e Controle de Fluxo",
        "url": "https://learn.microsoft.com/pt-br/dotnet/csharp/language-reference/tokens/interpolated",
        "materia_id": "modelos_linguagem_3",
        "resumo": "Guia oficial de Console.ReadLine(), operador de coalescência nula ??, strings interpoladas com especificadores como {media:F1}, if/else, ternário ?: e laço for.",
        "conteudo": (
            "`Console.ReadLine()` retorna `string?` (anulável) porque o fluxo de entrada pode encerrar retornando `null`. "
            "O operador de coalescência nula `??` fornece um valor seguro padrão caso o lado esquerdo seja `null`, ex.: `string entrada = Console.ReadLine() ?? \"0\";`. "
            "Strings interpoladas (`$\"Média: {media:F1}\"`) avaliam expressões C# dentro de chaves e aceitam especificadores de formato numérico (`F1` = 1 casa decimal, `F2` = 2 casas, `C` = moeda). "
            "Para decisões simples de retorno de valor, o operador ternário `condicao ? valorSeVerdadeiro : valorSeFalso` substitui um `if/else` de atribuição de forma enxuta."
        ),
    },
    {
        "id": "mslearn:csharp-list-t-colecoes",
        "titulo": "Microsoft Learn — Coleções Genéricas List<T>, Índices Base Zero e Laços foreach/while",
        "url": "https://learn.microsoft.com/pt-br/dotnet/api/system.collections.generic.list-1",
        "materia_id": "modelos_linguagem_3",
        "resumo": "Documentação oficial de List<T>: Add, RemoveAt, Count, indexação 0..Count-1, iteração segura com foreach e menus interativos com while.",
        "conteudo": (
            "`List<T>` (namespace `System.Collections.Generic`) representa uma lista fortemente tipada de tamanho dinâmico que cresce automaticamente na memória. "
            "Principais membros: `Add(item)` insere ao final em O(1) amortizado; `Count` retorna a quantidade atual de elementos; `RemoveAt(indice)` remove pelo índice base zero (`0` até `Count - 1`). "
            "Ao exibir menus numerados de `1` a `Count` para o usuário, é obrigatório converter o número digitado para índice subtraindo 1 (`tarefas.RemoveAt(numero - 1)`) após validar `numero >= 1 && numero <= tarefas.Count`. "
            "Use `foreach (var item in lista)` quando precisar ler todos os itens sem alterar a coleção; use `for` quando precisar do índice `i`; use `while` quando o número de repetições depender de uma condição em tempo de execução."
        ),
    },
    {
        "id": "mslearn:csharp-tryparse-excecoes-depuracao",
        "titulo": "Microsoft Learn — Validação int.TryParse, Tratamento try/catch e Depuração no VS Code",
        "url": "https://learn.microsoft.com/pt-br/dotnet/csharp/fundamentals/exceptions/",
        "materia_id": "modelos_linguagem_3",
        "resumo": "Diferença entre int.Parse (lança FormatException) e int.TryParse(texto, out int valor) (retorna bool sem travar), blocos try/catch/finally e Breakpoints.",
        "conteudo": (
            "`int.Parse(texto)` lança `FormatException` se o texto não for um número válido (ex.: `\"abc\"`) e `OverflowException` se exceder 32 bits. "
            "A recomendação oficial da Microsoft para validar entradas do usuário é `int.TryParse(texto, out int numero)`: retorna `true` se a conversão deu certo (preenchendo `numero`) e `false` caso contrário, sem o custo de lançar exceção. "
            "Quando uma operação pode falhar inesperadamente (I/O, rede, conversão externa), envolva-a em `try { ... } catch (FormatException ex) { ... }`. "
            "Na depuração, `Breakpoint` pausa a execução na linha escolhida, `Step Over` (F10) executa a linha atual sem entrar em métodos internos, `Step Into` (F11) entra no método e a janela de Inspeção (Watch/Locals) exibe o valor vivo de cada variável."
        ),
    },
    {
        "id": "mslearn:csharp-metodos-classes-poo",
        "titulo": "Microsoft Learn — Métodos, Parâmetros vs Argumentos, Escopo Local e Classes/Objetos em C#",
        "url": "https://learn.microsoft.com/pt-br/dotnet/csharp/fundamentals/types/classes",
        "materia_id": "modelos_linguagem_3",
        "resumo": "Modularização com métodos static, void vs retorno tipado, escopo local, declaração de classes, propriedades automáticas { get; set; } e instanciação com new.",
        "conteudo": (
            "Um método encapsula uma única responsabilidade coesa (`1 tarefa por método`), mantendo o método `Main` enxuto como orquestrador. "
            "**Parâmetros** são as variáveis declaradas na assinatura do método (`static double CalcularMedia(double n1, double n2)`), enquanto **argumentos** são os valores reais enviados na chamada (`CalcularMedia(7.5, 8.5)`). "
            "Métodos `void` executam ações sem retornar valor; métodos com tipo (`int`, `double`, `string`, `bool`) exigem `return` compatível em todos os caminhos. Variáveis declaradas dentro de um método têm **escopo local** e deixam de existir ao final da chamada. "
            "Em Programação Orientada a Objetos (POO), uma `class` é o molde que agrupa estado (**propriedades** como `public string Nome { get; set; } = \"\";`) e comportamento (**métodos** como `public void Apresentar()`). Cada `new Pessoa()` cria uma instância independente na memória."
        ),
    },
]


class PluginMicrosoftLearn(FontePlugin):
    """Consulta a documentação oficial Microsoft Learn (PT-BR) para C# e .NET com cache local."""

    id = "microsoft_learn"
    nome = "Microsoft Learn Docs (C# & .NET)"
    offline_capaz = True

    SEARCH_URL = "https://learn.microsoft.com/api/search"
    HEADERS = {
        "User-Agent": "ProjetoProfessor/0.2 (Academic Tutor; pt-BR)",
        "Accept": "application/json",
    }

    def __init__(self, armazenamento: ArmazenamentoBiblioteca) -> None:
        self.armazenamento = armazenamento

    def garantir_guias_curados(self) -> int:
        """Garante que os guias oficiais curados de C#/.NET estejam indexados localmente."""
        inseridos = 0
        for item in GUIAS_CURADOS_DOTNET:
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
            detalhes=f"Documentação oficial Microsoft Learn PT-BR ({total} guia(s) indexado(s) para C# e .NET).",
        )

    async def _buscar_api_online(
        self,
        query: str,
        materia_id: Optional[str],
        limite: int = 3,
    ) -> list[DocumentoBiblioteca]:
        docs: list[DocumentoBiblioteca] = []
        try:
            async with httpx.AsyncClient(
                timeout=4.0, headers=self.HEADERS, follow_redirects=True
            ) as client:
                resp = await client.get(
                    self.SEARCH_URL,
                    params={
                        "search": f"{query} csharp dotnet",
                        "locale": "pt-br",
                        "$top": str(limite),
                        "facet": "category",
                    },
                )
                if resp.status_code != 200:
                    return []
                resultados = resp.json().get("results", [])
                for item in resultados[:limite]:
                    titulo = str(item.get("title") or "").strip()
                    url = str(item.get("url") or "").strip()
                    desc = str(item.get("description") or "").strip()
                    if not titulo or not url:
                        continue
                    doc = DocumentoBiblioteca(
                        id=f"mslearn:{url}",
                        titulo=f"{titulo} (Microsoft Learn)",
                        conteudo=desc or titulo,
                        resumo=desc[:260] if desc else titulo,
                        fonte=self.id,
                        url=url,
                        confianca=0.92,
                        materia_id=materia_id or "modelos_linguagem_3",
                        metadados={"online": True},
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
        if materia_id and materia_id != "modelos_linguagem_3":
            return []

        docs = await self._buscar_api_online(query, materia_id, limite=limite)
        if docs:
            return docs

        cache = self.armazenamento.buscar_hibrido(
            query=query,
            materia_id=materia_id,
            fontes=[self.id],
            limite=limite,
        )
        return [r.documento for r in cache]

    async def sincronizar(self, materia: "Materia") -> int:
        if materia.id != "modelos_linguagem_3":
            return 0
        total = self.garantir_guias_curados()
        consultas = [
            "List<T> C#",
            "int.TryParse C#",
            "try catch FormatException C#",
            "metodos parametros retorno C#",
            "classes propriedades objetos C#",
        ]
        for q in consultas:
            extras = await self._buscar_api_online(q, materia.id, limite=2)
            total += len(extras)
        return total

