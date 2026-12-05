from __future__ import annotations

import json
import re
import shutil
from pathlib import Path
from typing import TYPE_CHECKING, Any, Optional
from urllib.parse import quote

import httpx
import pymupdf as fitz

from Biblioteca.armazenamento import ArmazenamentoBiblioteca
from Biblioteca.base import DocumentoBiblioteca, StatusPlugin

if TYPE_CHECKING:
    from Materias.carregador import CarregadorMaterias, Materia, ModuloMateria


# Mapeamento dos PDFs oficiais enviados pelo usuário para os módulos
FONTES_PDF_INICIAIS: list[dict[str, Any]] = [
    {
        "arquivo_destino": "ed1_aula6_ponteiros.pdf",
        "caminhos_origem": [
            r"C:\Users\igorx\.gemini\antigravity\brain\94c5371c-0a9c-4b03-bf65-f3fc83201093\.user_uploaded\media_1795605839422_6f584601.pdf",
            r"C:\Users\igorx\Downloads\20261028_153350_Aula 6 - PONTEIROS.pdf",
        ],
        "modulos": [
            {
                "materia_id": "estruturas_de_dados_1",
                "modulo_id": "m01_ponteiros_memoria",
                "pagina_inicio": 1,
                "pagina_fim": 23,
                "rotulo": "Aula 6 (Parte 1) — Ponteiros em C (Prof. Luiz Guilherme / MULTIVIX)",
            },
            {
                "materia_id": "estruturas_de_dados_1",
                "modulo_id": "m02_alocacao_dinamica",
                "pagina_inicio": 24,
                "pagina_fim": 40,
                "rotulo": "Aula 6 (Parte 2) — Alocação Dinâmica em C (Prof. Luiz Guilherme / MULTIVIX)",
            },
        ],
    },
    {
        "arquivo_destino": "ed1_aula4_matriz.pdf",
        "caminhos_origem": [
            r"C:\Users\igorx\.gemini\antigravity\brain\94c5371c-0a9c-4b03-bf65-f3fc83201093\.user_uploaded\media_1795605860966_63ff8edb.pdf",
            r"C:\Users\igorx\Downloads\2026924_124417_Aula 4 - Matriz.pdf",
        ],
        "modulos": [
            {
                "materia_id": "estruturas_de_dados_1",
                "modulo_id": "m03_matrizes_estruturadas",
                "pagina_inicio": 1,
                "pagina_fim": 19,
                "rotulo": "Aula 4 — Dados Estruturados: Matriz em C (Prof. Luiz Guilherme / MULTIVIX)",
            }
        ],
    },
    {
        "arquivo_destino": "ed1_aula5_bubble_selection.pdf",
        "caminhos_origem": [
            r"C:\Users\igorx\.gemini\antigravity\brain\94c5371c-0a9c-4b03-bf65-f3fc83201093\.user_uploaded\media_1795605839425_1c948839.pdf",
            r"C:\Users\igorx\Downloads\20261028_153315_Aula 5 - ORD. BUBLLE E SELECTION.pdf",
        ],
        "modulos": [
            {
                "materia_id": "estruturas_de_dados_1",
                "modulo_id": "m05_ordenacao_basica",
                "pagina_inicio": 1,
                "pagina_fim": 26,
                "rotulo": "Aula 5 — Ordenação Bubble Sort e Selection Sort em C (Prof. Luiz Guilherme / MULTIVIX)",
            }
        ],
    },
    {
        "arquivo_destino": "ed1_aula7_ordenacao.pdf",
        "caminhos_origem": [
            r"C:\Users\igorx\.gemini\antigravity\brain\94c5371c-0a9c-4b03-bf65-f3fc83201093\.user_uploaded\media_1795605712646_def91417.pdf",
            r"C:\Users\igorx\Downloads\20261110_192741_Aula 7 - ORD.pdf",
        ],
        "modulos": [
            {
                "materia_id": "estruturas_de_dados_1",
                "modulo_id": "m06_insertion_sort",
                "pagina_inicio": 1,
                "pagina_fim": 9,
                "rotulo": "Aula 7 (Parte 1) — Algoritmo Insertion Sort em C (Prof. Luiz Guilherme / MULTIVIX)",
            },
            {
                "materia_id": "estruturas_de_dados_1",
                "modulo_id": "m07_merge_quick_sort",
                "pagina_inicio": 10,
                "pagina_fim": 18,
                "rotulo": "Aula 7 (Parte 2) — Algoritmo Merge Sort em C (Prof. Luiz Guilherme / MULTIVIX)",
            },
        ],
    },
    {
        "arquivo_destino": "ed1_aula8_quicksort.pdf",
        "caminhos_origem": [
            r"D:\ProjetoProfessor\Biblioteca\dados\slides_pdf\ed1_aula8_quicksort.pdf",
        ],
        "modulos": [
            {
                "materia_id": "estruturas_de_dados_1",
                "modulo_id": "m07_merge_quick_sort",
                "pagina_inicio": 1,
                "pagina_fim": 16,
                "rotulo": "Aula 8 — Algoritmo Quick Sort em C (Prof. Luiz Guilherme / MULTIVIX)",
            }
        ],
    },
    {
        "arquivo_destino": "rc1_aula5_ip.pdf",
        "caminhos_origem": [
            r"c:\Users\igorx\Downloads\20261028_153430_Aula 5 - IP (1) (1).pdf",
            r"c:\Users\igorx\Downloads\20261028_153430_Aula 5 - IP.pdf",
        ],
        "modulos": [
            {
                "materia_id": "redes_de_computadores_1",
                "modulo_id": "m05_camada_rede_ip",
                "pagina_inicio": 1,
                "pagina_fim": 41,
                "rotulo": "Aula 5 — Endereçamento IP e Roteamento (Prof. Luiz Guilherme / MULTIVIX)",
            }
        ],
    },
    {
        "arquivo_destino": "rc1_aula6_subredes.pdf",
        "caminhos_origem": [
            r"c:\Users\igorx\Downloads\20261110_192938_Aula 6 - Sub redes (1).pdf",
            r"c:\Users\igorx\Downloads\20261110_192938_Aula 6 - Sub redes.pdf",
        ],
        "modulos": [
            {
                "materia_id": "redes_de_computadores_1",
                "modulo_id": "m06_subredes_guia",
                "pagina_inicio": 1,
                "pagina_fim": 24,
                "rotulo": "Aula 6 — Guia Visual de Sub-redes IPv4 (Prof. Luiz Guilherme / MULTIVIX)",
            }
        ],
    },
]


# Tópicos da Wikipédia (EN/PT) que possuem diagramas e ilustrações técnicas reais na Wikimedia Commons
TOPICOS_IMAGENS_WIKIMEDIA: dict[str, list[tuple[str, str, str]]] = {
    "m01_ponteiros_memoria": [
        ("en", "Pointer_(computer_programming)", "Diagrama Oficial de Ponteiro Apontando para Endereço de Memória"),
        ("en", "Call_stack", "Estrutura Visual da Memória Stack e Variáveis Locais em C"),
        ("en", "C_(programming_language)", "Linguagem C Padrão ANSI/ISO (Dennis Ritchie)"),
    ],
    "m02_alocacao_dinamica": [
        ("en", "C_dynamic_memory_allocation", "Alocação Dinâmica de Memória na Heap (malloc, calloc, realloc, free)"),
        ("en", "Memory_leak", "Ilustração de Vazamento de Memória (Memory Leak) e Blocos na RAM"),
        ("en", "Buffer_overflow", "Estouro de Buffer (Buffer Overflow) em Memória Contígua"),
    ],
    "m03_matrizes_estruturadas": [
        ("en", "Pascal%27s_triangle", "Triângulo de Pascal — Regra de Soma a[i-1][j-1] + a[i-1][j]"),
        ("en", "Row-_and_column-major_order", "Disposição Linear de Matrizes 2D na Memória RAM em C"),
        ("en", "Matrix_(mathematics)", "Estrutura Matricial de Linhas (i) e Colunas (j)"),
    ],
    "m04_recursividade_c": [
        ("en", "Recursion_(computer_science)", "Árvore de Chamadas Recursivas e Divisão de Subproblemas"),
        ("en", "Call_stack", "Empilhamento de Stack Frames na Pilha de Execução (Call Stack)"),
        ("en", "Binary_search", "Busca Binária Recursiva Dividindo o Vetor Ordenado ao Meio"),
    ],
    "m05_ordenacao_basica": [
        ("en", "Bubble_sort", "Visualização do Algoritmo Bubble Sort (Flutuação do Maior Valor)"),
        ("en", "Selection_sort", "Visualização do Selection Sort (Seleção do Menor Elemento)"),
        ("en", "Sorting_algorithm", "Comparativo Visual de Complexidade e Estabilidade na Ordenação"),
    ],
    "m06_insertion_sort": [
        ("en", "Insertion_sort", "Visualização Passo a Passo do Algoritmo Insertion Sort"),
        ("en", "Sorting_algorithm", "Ordenação Estável In-Place por Inserção de Cartas"),
    ],
    "m07_merge_quick_sort": [
        ("en", "Merge_sort", "Árvore de Divisão e Conquista do Algoritmo Merge Sort O(N log N)"),
        ("en", "Quicksort", "Particionamento por Pivô do Algoritmo Quick Sort"),
        ("en", "Divide-and-conquer_algorithm", "Paradigma Dividir, Conquistar e Combinar"),
    ],
    "m01_introducao_redes": [
        ("en", "Computer_network", "Topologia e Arquitetura de Redes de Computadores"),
        ("en", "Packet_switching", "Comutação de Pacotes Store-and-Forward em Roteadores"),
        ("en", "Internet_protocol_suite", "Infraestrutura Global de Roteamento de Pacotes"),
    ],
    "m02_osi_tcpip": [
        ("en", "OSI_model", "As 7 Camadas do Modelo OSI e Encapsulamento de PDUs"),
        ("en", "Internet_protocol_suite", "Pilha de Protocolos TCP/IP e Fluxo entre Camadas"),
        ("en", "Encapsulation_(networking)", "Encapsulamento: Dados → Segmento → Pacote → Quadro"),
    ],
    "m03_camada_aplicacao": [
        ("en", "Domain_Name_System", "Hierarquia de Resolução de Nomes DNS (Raiz, TLD, Autoritativo)"),
        ("en", "HTTP", "Arquitetura Cliente-Servidor HTTP Request / Response"),
        ("en", "Transport_Layer_Security", "Conexão Segura HTTPS / TLS na Camada de Aplicação"),
    ],
    "m04_camada_transporte": [
        ("en", "Transmission_Control_Protocol", "Protocolo TCP e Estabelecimento Three-Way Handshake"),
        ("en", "User_Datagram_Protocol", "Cabeçalho Enxuto do Protocolo UDP Sem Conexão"),
        ("en", "Network_socket", "Multiplexação por Portas e Sockets de Rede"),
    ],
    "m05_camada_rede_ip": [
        ("en", "IPv4", "Estrutura de 32 Bits (4 Octetos) do Endereço IPv4"),
        ("en", "Classless_Inter-Domain_Routing", "Roteamento CIDR e Agregação de Super-redes (/24 vs /23)"),
        ("en", "Router_(computing)", "Roteador Interligando Redes Distintas (Gateway Padrão)"),
    ],
    "m06_subredes_guia": [
        ("en", "Subnetwork", "Divisão Lógica de Rede em Sub-redes (Network ID + Host ID)"),
        ("en", "Classless_Inter-Domain_Routing", "Máscara de Sub-rede por Prefixo CIDR (/24 a /30)"),
        ("en", "Broadcast_address", "Endereçamento de Broadcast e Domínios de Sub-rede"),
    ],
    "m07_camada_enlace": [
        ("en", "Ethernet_frame", "Estrutura do Quadro Ethernet IEEE 802.3 e Endereço MAC"),
        ("en", "Address_Resolution_Protocol", "Funcionamento do Protocolo ARP (Broadcast Request → Unicast Reply)"),
        ("en", "Network_switch", "Switch Camada 2 e Tabela CAM de Autoaprendizado MAC"),
    ],
    "m01_fundamentos_csharp_dotnet": [
        ("en", ".NET", "Arquitetura da Plataforma .NET (SDK, Runtime CLR e Bibliotecas)"),
        ("en", "C_Sharp_(programming_language)", "Linguagem C# e Compilação para Intermediate Language (IL)"),
    ],
    "m02_entrada_saida_decisoes": [
        ("en", "Conditional_(computer_programming)", "Fluxograma de Decisão Condicional if / else e Operador Ternário"),
        ("en", "For_loop", "Estrutura de Repetição Controlada por Contador (Laço for)"),
    ],
    "m03_colecoes_list_loops": [
        ("en", "Dynamic_array", "Lista Dinâmica Genérica List<T> e Indexação Baseada em Zero (0..Count-1)"),
        ("en", "While_loop", "Fluxograma do Ciclo while (Condição → Corpo → Atualização)"),
    ],
    "m04_validacao_excecoes_depuracao": [
        ("en", "Exception_handling", "Fluxo de Captura e Tratamento de Exceções (try / catch)"),
        ("en", "Debugger", "Depuração com Breakpoints, Step Over e Inspeção de Variáveis"),
    ],
    "m05_metodos_parametros_retorno": [
        ("en", "Subroutine", "Modularização por Métodos: Parâmetros de Entrada, Execução e Retorno"),
        ("en", "Call_stack", "Escopo de Variáveis Locais e Pilha de Chamadas de Métodos"),
    ],
    "m06_projeto_tarefas_poo": [
        ("en", "Class_(computer_programming)", "Modelagem Orientada a Objetos: Classe (Molde), Objeto, Propriedades e Métodos"),
        ("en", "Object-oriented_programming", "Encapsulamento de Estado e Comportamento em C#"),
    ],
}


class PluginSlidesImagens:
    """
    Plugin oficial da Biblioteca para:
    1. Renderizar e servir os Slides Reais em alta definição (PNG 16:9) extraídos dos PDFs do professor;
    2. Gerar decks de slides 16:9 reais em PNG/PDF para módulos complementares;
    3. Buscar e cachear imagens ilustrativas técnicas reais (Wikimedia Commons / Wikipédia).
    """

    id = "slides_imagens"
    nome = "Slides Reais (PDF/PNG) & Imagens Ilustrativas"
    offline_capaz = True

    def __init__(
        self,
        armazenamento: ArmazenamentoBiblioteca,
        carregador: "CarregadorMaterias",
        pasta_dados: Optional[Path] = None,
    ) -> None:
        self.armazenamento = armazenamento
        self.carregador = carregador
        raiz_dados = Path(pasta_dados) if pasta_dados else Path(__file__).resolve().parent.parent / "dados"
        self.pasta_pdfs = raiz_dados / "slides_pdf"
        self.pasta_renderizados = raiz_dados / "slides_renderizados"
        self.pasta_imagens_cache = raiz_dados / "imagens_ilustrativas"
        self.arquivo_gslides = raiz_dados / "slides_gslides.json"
        self.pasta_pdfs.mkdir(parents=True, exist_ok=True)
        self.pasta_renderizados.mkdir(parents=True, exist_ok=True)
        self.pasta_imagens_cache.mkdir(parents=True, exist_ok=True)

    def _carregar_registro_gslides(self) -> dict[str, Any]:
        if self.arquivo_gslides.exists():
            try:
                return json.loads(self.arquivo_gslides.read_text(encoding="utf-8"))
            except Exception:
                return {}
        return {}

    def _copiar_pdfs_iniciais(self) -> None:
        """Copia os PDFs enviados pelo aluno para a pasta oficial Biblioteca/dados/slides_pdf/."""
        for item in FONTES_PDF_INICIAIS:
            destino = self.pasta_pdfs / item["arquivo_destino"]
            if destino.exists() and destino.stat().st_size > 1000:
                continue
            for caminho_str in item["caminhos_origem"]:
                try:
                    origem = Path(caminho_str)
                    if origem.exists() and origem.stat().st_size > 1000:
                        shutil.copy2(origem, destino)
                        break
                except OSError:
                    continue

    def _renderizar_paginas_pdf_para_modulo(
        self,
        pdf_path: Path,
        modulo_id: str,
        pagina_inicio: int,
        pagina_fim: int,
        rotulo_fonte: str,
        pdf_nome: str,
    ) -> list[dict[str, Any]]:
        """Renderiza um intervalo de páginas de um PDF em imagens PNG 16:9 de alta nitidez."""
        pasta_mod = self.pasta_renderizados / modulo_id
        pasta_mod.mkdir(parents=True, exist_ok=True)
        meta_path = pasta_mod / "manifesto.json"

        if meta_path.exists():
            try:
                dados = json.loads(meta_path.read_text(encoding="utf-8"))
                if dados.get("slides") and len(dados["slides"]) >= (pagina_fim - pagina_inicio + 1):
                    primeiro_png = pasta_mod / dados["slides"][0]["arquivo_png"]
                    if primeiro_png.exists():
                        return dados["slides"]
            except Exception:
                pass

        doc = fitz.open(str(pdf_path))
        total_pags = len(doc)
        ini_idx = max(0, pagina_inicio - 1)
        fim_idx = min(total_pags - 1, pagina_fim - 1)

        slides_info: list[dict[str, Any]] = []
        numero_slide = 1

        for p_idx in range(ini_idx, fim_idx + 1):
            page = doc[p_idx]
            # Renderiza com escala 2.0x (~1920px de largura) para nitidez total na lousa
            pix = page.get_pixmap(matrix=fitz.Matrix(2.0, 2.0), alpha=False)
            nome_png = f"slide_{numero_slide:03d}.png"
            caminho_png = pasta_mod / nome_png
            pix.save(str(caminho_png))

            texto_pag = (page.get_text("text") or "").strip()
            linhas = [ln.strip() for ln in texto_pag.splitlines() if len(ln.strip()) > 2]
            titulo_slide = linhas[0][:95] if linhas else f"Slide {numero_slide}"
            resumo_slide = " · ".join(linhas[1:4])[:220] if len(linhas) > 1 else ""

            slides_info.append(
                {
                    "numero": numero_slide,
                    "pagina_original": p_idx + 1,
                    "titulo": titulo_slide,
                    "resumo_texto": resumo_slide,
                    "arquivo_png": nome_png,
                    "imagem_url": f"/api/midia/slides/{modulo_id}/{nome_png}",
                    "pdf_url": f"/api/midia/pdfs/{pdf_nome}#page={p_idx + 1}",
                    "origem": rotulo_fonte,
                    "eh_pdf_original": True,
                }
            )
            numero_slide += 1

        doc.close()
        meta_path.write_text(
            json.dumps({"modulo_id": modulo_id, "slides": slides_info}, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        return slides_info

    def _gerar_slides_visuais_para_modulo_sem_pdf(
        self,
        materia: "Materia",
        modulo: "ModuloMateria",
        conteudo_md: str,
    ) -> list[dict[str, Any]]:
        """
        Gera um deck de slides widescreen 16:9 (1600x900) em PNG e PDF usando PyMuPDF
        para os módulos que não possuem arquivo PDF externo próprio.
        """
        pasta_mod = self.pasta_renderizados / modulo.id
        pasta_mod.mkdir(parents=True, exist_ok=True)
        meta_path = pasta_mod / "manifesto.json"
        pdf_gerado_nome = f"{modulo.id}_slides.pdf"
        pdf_gerado_path = self.pasta_pdfs / pdf_gerado_nome

        if meta_path.exists():
            try:
                dados = json.loads(meta_path.read_text(encoding="utf-8"))
                if dados.get("slides"):
                    primeiro_png = pasta_mod / dados["slides"][0]["arquivo_png"]
                    if primeiro_png.exists():
                        return dados["slides"]
            except Exception:
                pass

        secoes = [s.strip() for s in re.split(r"(?m)^(?=##\s+)", conteudo_md.strip()) if s.strip()]
        if not secoes:
            secoes = [f"## {modulo.titulo}\n{modulo.resumo}"]

        doc = fitz.open()
        largura, altura = 960, 540
        eh_redes = materia.id == "redes_de_computadores_1"
        cor_primaria = (0.05, 0.55, 0.85) if eh_redes else (0.06, 0.72, 0.50)

        slides_info: list[dict[str, Any]] = []

        # Slide 1: Capa Oficial do Módulo
        p_capa = doc.new_page(width=largura, height=altura)
        p_capa.draw_rect(fitz.Rect(0, 0, largura, altura), color=(0.04, 0.08, 0.14), fill=(0.04, 0.08, 0.14))
        p_capa.draw_rect(fitz.Rect(0, 0, largura, 14), color=cor_primaria, fill=cor_primaria)
        p_capa.draw_rect(fitz.Rect(48, 56, largura - 48, altura - 56), color=(0.15, 0.24, 0.36), fill=(0.06, 0.11, 0.19), width=1.5)

        p_capa.insert_textbox(
            fitz.Rect(84, 88, largura - 84, 130),
            f"{materia.codigo} · {materia.nome.upper()} · PROJETOPROFESSOR / MULTIVIX",
            fontsize=13,
            fontname="helv",
            color=cor_primaria,
        )
        p_capa.insert_textbox(
            fitz.Rect(84, 145, largura - 84, 275),
            f"Módulo {modulo.ordem}: {modulo.titulo}",
            fontsize=28,
            fontname="hebo",
            color=(0.96, 0.98, 1.0),
        )
        p_capa.insert_textbox(
            fitz.Rect(84, 285, largura - 84, 385),
            modulo.resumo,
            fontsize=16,
            fontname="helv",
            color=(0.78, 0.84, 0.92),
        )
        topicos_txt = "  •  ".join(modulo.topicos[:4])
        p_capa.insert_textbox(
            fitz.Rect(84, 410, largura - 84, 465),
            f"Tópicos da Aula:  {topicos_txt}",
            fontsize=13,
            fontname="hebo",
            color=(0.98, 0.82, 0.35),
        )

        # Slides de Conteúdo
        for idx, secao in enumerate(secoes, start=2):
            page = doc.new_page(width=largura, height=altura)
            page.draw_rect(fitz.Rect(0, 0, largura, altura), color=(0.04, 0.08, 0.14), fill=(0.04, 0.08, 0.14))
            page.draw_rect(fitz.Rect(0, 0, largura, 68), color=(0.07, 0.13, 0.22), fill=(0.07, 0.13, 0.22))
            page.draw_rect(fitz.Rect(0, 66, largura, 69), color=cor_primaria, fill=cor_primaria)

            linhas = [ln.strip() for ln in secao.splitlines() if ln.strip()]
            titulo_sec = linhas[0].lstrip("#").strip() if linhas else modulo.titulo

            page.insert_textbox(
                fitz.Rect(36, 18, largura - 160, 56),
                titulo_sec,
                fontsize=18,
                fontname="hebo",
                color=(0.95, 0.98, 1.0),
            )
            page.insert_textbox(
                fitz.Rect(largura - 150, 22, largura - 30, 52),
                f"Slide {idx}",
                fontsize=13,
                fontname="hebo",
                color=cor_primaria,
                align=2,
            )

            # Extrai bloco de código se houver
            match_cod = re.search(r"```[a-zA-Z0-9_-]*\n(.*?)```", secao, flags=re.DOTALL)
            codigo_bloco = match_cod.group(1).strip() if match_cod else ""
            texto_sem_cod = re.sub(r"```.*?```", "", "\n".join(linhas[1:]), flags=re.DOTALL).strip()

            linhas_limpas: list[str] = []
            for ln in texto_sem_cod.splitlines():
                l = ln.strip()
                if not l or l.startswith("|---") or l.startswith("|:--"):
                    continue
                l = re.sub(r"\*\*(.+?)\*\*", r"\1", l)
                l = re.sub(r"`([^`]+)`", r"\1", l)
                if l.startswith("- ") or l.startswith("* "):
                    l = "•  " + l[2:]
                elif l.startswith("### "):
                    l = "▸ " + l[4:].upper()
                linhas_limpas.append(l)

            corpo_final = "\n\n".join(linhas_limpas[:9])

            if codigo_bloco:
                # Layout 2 colunas: Explicação à esquerda + Código à direita
                page.draw_rect(fitz.Rect(32, 92, 485, altura - 36), color=(0.14, 0.22, 0.34), fill=(0.06, 0.11, 0.18), width=1)
                page.insert_textbox(
                    fitz.Rect(48, 108, 470, altura - 50),
                    corpo_final,
                    fontsize=13.5,
                    fontname="helv",
                    color=(0.88, 0.92, 0.96),
                )
                page.draw_rect(fitz.Rect(502, 92, largura - 32, altura - 36), color=cor_primaria, fill=(0.02, 0.05, 0.09), width=1.2)
                cod_curto = "\n".join(codigo_bloco.splitlines()[:18])
                page.insert_textbox(
                    fitz.Rect(516, 106, largura - 44, altura - 48),
                    cod_curto,
                    fontsize=10.5,
                    fontname="cour",
                    color=(0.45, 0.95, 0.72),
                )
            else:
                page.draw_rect(fitz.Rect(36, 92, largura - 36, altura - 36), color=(0.14, 0.22, 0.34), fill=(0.06, 0.11, 0.18), width=1)
                page.insert_textbox(
                    fitz.Rect(56, 112, largura - 56, altura - 52),
                    corpo_final,
                    fontsize=15,
                    fontname="helv",
                    color=(0.90, 0.94, 0.98),
                )

        doc.save(str(pdf_gerado_path))

        # Agora renderiza todas as páginas para PNGs de alta definição
        for idx_p, page in enumerate(doc, start=1):
            pix = page.get_pixmap(matrix=fitz.Matrix(1.75, 1.75), alpha=False)
            nome_png = f"slide_{idx_p:03d}.png"
            pix.save(str(pasta_mod / nome_png))
            titulo_s = f"{modulo.titulo} — Slide {idx_p}"
            if idx_p == 1:
                titulo_s = f"Capa: {modulo.titulo}"
            elif idx_p - 2 < len(secoes):
                primeira_ln = secoes[idx_p - 2].splitlines()[0].lstrip("#").strip()
                if primeira_ln:
                    titulo_s = primeira_ln

            slides_info.append(
                {
                    "numero": idx_p,
                    "pagina_original": idx_p,
                    "titulo": titulo_s,
                    "resumo_texto": modulo.resumo,
                    "arquivo_png": nome_png,
                    "imagem_url": f"/api/midia/slides/{modulo.id}/{nome_png}",
                    "pdf_url": f"/api/midia/pdfs/{pdf_gerado_nome}#page={idx_p}",
                    "origem": f"Deck Visual 16:9 — {materia.nome}",
                    "eh_pdf_original": False,
                }
            )

        doc.close()
        meta_path.write_text(
            json.dumps({"modulo_id": modulo.id, "slides": slides_info}, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        return slides_info

    def preparar_todos_os_slides(self) -> int:
        """
        Garante que todos os 14 módulos tenham seus decks de slides PNG renderizados.
        Prioriza os decks unificados gerados via Google Slides (slides_gslides.json).
        """
        self._copiar_pdfs_iniciais()
        registro_gs = self._carregar_registro_gslides()
        modulos_prontos: set[str] = set()
        total_slides = 0

        # 1. Prioridade Máxima: Decks unificados criados no Google Slides (estilo Prof. Luiz)
        for mod_id, info_gs in registro_gs.items():
            pdf_nome = info_gs.get("pdf") or f"{mod_id}_deck.pdf"
            pdf_path = self.pasta_pdfs / pdf_nome
            if not pdf_path.exists():
                continue
            doc_tmp = fitz.open(str(pdf_path))
            n_pags = len(doc_tmp)
            doc_tmp.close()

            slides = self._renderizar_paginas_pdf_para_modulo(
                pdf_path=pdf_path,
                modulo_id=mod_id,
                pagina_inicio=1,
                pagina_fim=n_pags,
                rotulo_fonte="Google Slides Unificado (Estilo Prof. Luiz + Prof. Atlas)",
                pdf_nome=pdf_nome,
            )
            # Enriquece manifesto com URL do Google Slides e notas do apresentador
            notas_gs = info_gs.get("notas") or []
            titulos_gs = info_gs.get("titulos") or []
            url_gs = info_gs.get("url") or ""
            for idx_s, s_item in enumerate(slides):
                if idx_s < len(titulos_gs) and titulos_gs[idx_s]:
                    s_item["titulo"] = titulos_gs[idx_s]
                if idx_s < len(notas_gs) and notas_gs[idx_s]:
                    s_item["resumo_texto"] = notas_gs[idx_s]
                if url_gs:
                    s_item["google_slides_url"] = url_gs
            meta_path = self.pasta_renderizados / mod_id / "manifesto.json"
            meta_path.write_text(
                json.dumps({"modulo_id": mod_id, "google_slides_url": url_gs, "slides": slides}, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            modulos_prontos.add(mod_id)
            total_slides += len(slides)

        # 2. Fallback: PDFs originais enviados pelo usuário para módulos ainda sem Google Slides
        for item in FONTES_PDF_INICIAIS:
            pdf_path = self.pasta_pdfs / item["arquivo_destino"]
            if not pdf_path.exists():
                continue
            for m_cfg in item["modulos"]:
                if m_cfg["modulo_id"] in modulos_prontos:
                    continue
                slides = self._renderizar_paginas_pdf_para_modulo(
                    pdf_path=pdf_path,
                    modulo_id=m_cfg["modulo_id"],
                    pagina_inicio=m_cfg["pagina_inicio"],
                    pagina_fim=m_cfg["pagina_fim"],
                    rotulo_fonte=m_cfg["rotulo"],
                    pdf_nome=item["arquivo_destino"],
                )
                modulos_prontos.add(m_cfg["modulo_id"])
                total_slides += len(slides)

        # 3. Fallback final: gera deck visual 16:9 local
        for mat in self.carregador.listar_materias():
            for mod in mat.modulos:
                if mod.id not in modulos_prontos:
                    md = self.carregador.ler_conteudo_modulo(mat.id, mod.id)
                    slides = self._gerar_slides_visuais_para_modulo_sem_pdf(mat, mod, md)
                    total_slides += len(slides)

        return total_slides

    def obter_slides_modulo(self, materia_id: str, modulo_id: str) -> list[dict[str, Any]]:
        """Retorna a lista de slides PNG renderizados de um módulo com cache-busting (?v=mtime)."""
        meta_path = self.pasta_renderizados / modulo_id / "manifesto.json"
        if not meta_path.exists():
            self.preparar_todos_os_slides()
        if meta_path.exists():
            try:
                dados = json.loads(meta_path.read_text(encoding="utf-8"))
                slides = dados.get("slides", [])
                for s in slides:
                    arq_png = s.get("arquivo_png")
                    if arq_png:
                        png_path = self.pasta_renderizados / modulo_id / arq_png
                        if png_path.exists():
                            versao = int(png_path.stat().st_mtime)
                            url_base = str(s.get("imagem_url", "")).split("?")[0]
                            s["imagem_url"] = f"{url_base}?v={versao}"
                return slides
            except Exception:
                return []
        return []

    def importar_pdf_customizado(
        self,
        materia_id: str,
        modulo_id: str,
        nome_arquivo: str,
        conteudo_bytes: bytes,
    ) -> list[dict[str, Any]]:
        """Permite ao usuário enviar um novo arquivo PDF de slides para qualquer módulo."""
        nome_seguro = re.sub(r"[^a-zA-Z0-9_.-]", "_", nome_arquivo)
        if not nome_seguro.lower().endswith(".pdf"):
            nome_seguro += ".pdf"
        pdf_path = self.pasta_pdfs / f"{modulo_id}_{nome_seguro}"
        pdf_path.write_bytes(conteudo_bytes)

        # Limpa manifesto antigo para forçar nova renderização
        pasta_mod = self.pasta_renderizados / modulo_id
        if pasta_mod.exists():
            shutil.rmtree(pasta_mod, ignore_errors=True)

        doc = fitz.open(str(pdf_path))
        total_pags = len(doc)
        doc.close()

        return self._renderizar_paginas_pdf_para_modulo(
            pdf_path=pdf_path,
            modulo_id=modulo_id,
            pagina_inicio=1,
            pagina_fim=total_pags,
            rotulo_fonte=f"Slides PDF Importados ({nome_arquivo})",
            pdf_nome=pdf_path.name,
        )

    async def obter_imagens_ilustrativas(self, modulo_id: str) -> list[dict[str, Any]]:
        """
        Busca e cacheia diagramas e ilustrações técnicas reais da Wikimedia Commons / Wikipédia
        para enriquecer visualmente o módulo.
        """
        cache_file = self.pasta_imagens_cache / f"{modulo_id}.json"
        if cache_file.exists():
            try:
                cached = json.loads(cache_file.read_text(encoding="utf-8"))
                if isinstance(cached, list) and len(cached) > 0:
                    return cached
            except Exception:
                pass

        topicos = TOPICOS_IMAGENS_WIKIMEDIA.get(modulo_id, [])
        imagens: list[dict[str, Any]] = []
        headers = {
            "User-Agent": "ProjetoProfessor/0.1 (https://localhost; educational-tutor)"
        }

        if topicos:
            try:
                async with httpx.AsyncClient(timeout=4.5, headers=headers, follow_redirects=True) as client:
                    for lang, slug, legenda in topicos:
                        url = f"https://{lang}.wikipedia.org/api/rest_v1/page/summary/{slug}"
                        try:
                            resp = await client.get(url)
                            if resp.status_code != 200:
                                continue
                            dados = resp.json()
                            thumb = (dados.get("thumbnail") or {}).get("source")
                            orig = (dados.get("originalimage") or {}).get("source")
                            img_url = thumb or orig
                            if not img_url:
                                continue
                            imagens.append(
                                {
                                    "titulo": legenda,
                                    "topico_wiki": dados.get("title") or slug,
                                    "descricao": (dados.get("extract") or "")[:240],
                                    "imagem_url": img_url,
                                    "pagina_url": (
                                        dados.get("content_urls", {})
                                        .get("desktop", {})
                                        .get("page")
                                        or f"https://{lang}.wikipedia.org/wiki/{quote(slug)}"
                                    ),
                                    "fonte": "Wikimedia Commons / Wikipédia",
                                }
                            )
                        except Exception:
                            continue
            except Exception:
                pass

        if imagens:
            cache_file.write_text(
                json.dumps(imagens, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
        return imagens

    async def status(self) -> StatusPlugin:
        total_pngs = len(list(self.pasta_renderizados.glob("*/*.png")))
        total_pdfs = len(list(self.pasta_pdfs.glob("*.pdf")))
        return StatusPlugin(
            id=self.id,
            nome=self.nome,
            ativo=True,
            disponivel=total_pngs > 0,
            offline_capaz=True,
            total_documentos=total_pngs,
            detalhes=f"{total_pngs} slides PNG HD renderizados a partir de {total_pdfs} decks PDF + Wikimedia Commons.",
        )

    async def buscar(
        self,
        query: str,
        materia_id: Optional[str] = None,
        limite: int = 2,
        materia: Optional["Materia"] = None,
    ) -> list[DocumentoBiblioteca]:
        return []
