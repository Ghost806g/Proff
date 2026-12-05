"""
Gerador de decks no Google Slides (estilo dos slides do Prof. Luiz Guilherme / MULTIVIX).

Lê os roteiros em Materias/<materia>/slides/<modulo>.json, cria (ou recria) uma
apresentação no Google Slides para cada módulo, exporta o PDF para
Biblioteca/dados/slides_pdf/ e registra tudo em Biblioteca/dados/slides_gslides.json.

Uso:
    python -m Biblioteca.gerar_slides_gslides                 # todos os módulos
    python -m Biblioteca.gerar_slides_gslides m05_camada_rede_ip
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

RAIZ = Path(__file__).resolve().parent.parent
PASTA_MATERIAS = RAIZ / "Materias"
PASTA_DADOS = RAIZ / "Biblioteca" / "dados"
PASTA_PDFS = PASTA_DADOS / "slides_pdf"
REGISTRO = PASTA_DADOS / "slides_gslides.json"

# Paleta inspirada nos slides do Prof. Luiz (fundo branco, barra vermelha, título preto)
VERMELHO = "#C0161D"
VERMELHO_CLARO = "#FDECEC"
PRETO = "#141414"
CINZA_TEXTO = "#333333"
CINZA_SUAVE = "#8A8A8A"
CINZA_PONTOS = "#C4C4C4"
FUNDO_CODIGO = "#F6F7F9"
BORDA_CODIGO = "#D5D8DD"
FONTE = "Arial"
FONTE_CODIGO = "Courier New"

W, H = 720, 405  # tamanho padrão 16:9 do Google Slides (pt)


def _gslides_exe() -> str:
    exe = shutil.which("gslides")
    if not exe:
        raise RuntimeError("CLI 'gslides' não encontrado no PATH. Rode o setup do plugin Google Slides.")
    return exe


def _rodar(args: list[str], tentativas: int = 3) -> str:
    ultimo_erro = ""
    for tentativa in range(1, tentativas + 1):
        try:
            proc = subprocess.run(
                [_gslides_exe(), *args],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=90,
            )
            if proc.returncode == 0:
                return proc.stdout
            ultimo_erro = f"gslides {' '.join(args[:3])} falhou:\n{proc.stdout}\n{proc.stderr}"
        except subprocess.TimeoutExpired:
            ultimo_erro = f"gslides {' '.join(args[:3])} excedeu timeout de 90s"
        if tentativa < tentativas:
            time.sleep(3 * tentativa)
    raise RuntimeError(ultimo_erro)


# ---------------------------------------------------------------- elementos

def _caixa(slide: str, texto: str, x: float, y: float, w: float, h: float, **estilo: Any) -> dict[str, Any]:
    op: dict[str, Any] = {
        "op": "add-textbox",
        "slide": slide,
        "text": texto,
        "x": round(x, 1),
        "y": round(y, 1),
        "width": round(w, 1),
        "height": round(h, 1),
        "font_family": estilo.pop("font_family", FONTE),
    }
    op.update(estilo)
    return op


def _forma(slide: str, x: float, y: float, w: float, h: float, cor: str, tipo: str = "RECTANGLE") -> dict[str, Any]:
    return {
        "op": "add-shape",
        "slide": slide,
        "shape_type": tipo,
        "x": round(x, 1),
        "y": round(y, 1),
        "width": round(w, 1),
        "height": round(h, 1),
        "background_color": cor,
    }


def _pontos(slide: str, x0: float, y0: float, cols: int, linhas: int, passo: float = 15, tam: float = 5) -> list[dict[str, Any]]:
    ops = []
    for j in range(linhas):
        for i in range(cols):
            ops.append(_forma(slide, x0 + i * passo, y0 + j * passo, tam, tam, CINZA_PONTOS, "ELLIPSE"))
    return ops


def _moldura(slide: str, titulo: str, rodape: str, numero: int, total: int) -> list[dict[str, Any]]:
    """Fundo branco + barra vermelha + título grande + pontinhos + rodapé."""
    tam_titulo = 28 if len(titulo) <= 42 else 24 if len(titulo) <= 58 else 20
    ops: list[dict[str, Any]] = [
        {"op": "set-background", "slide": slide, "color": "#FFFFFF"},
        _forma(slide, 26, 0, 13, 84, VERMELHO),
        _caixa(slide, titulo, 54, 18, 540, 62, font_size=tam_titulo, bold=True, color=PRETO, content_alignment="MIDDLE"),
        *_pontos(slide, 618, 14, 6, 4),
        _forma(slide, 54, 384, 612, 0.8, "#E3E3E3"),
        _caixa(slide, rodape, 54, 386, 520, 16, font_size=8, color=CINZA_SUAVE),
        _caixa(slide, f"{numero} / {total}", 600, 386, 66, 16, font_size=8, color=CINZA_SUAVE, alignment="END"),
    ]
    return ops


def _tamanho_lista(itens: list[str], base: int = 18) -> int:
    total = sum(len(t) for t in itens)
    if total > 520:
        return base - 4
    if total > 400:
        return base - 3
    if total > 300:
        return base - 2
    return base


def _texto_lista(itens: list[str], marcador: str = "•") -> str:
    return "\n".join(f"{marcador}  {t}" for t in itens)


def _tamanho_codigo(codigo: str) -> float:
    linhas = codigo.splitlines() or [""]
    n = len(linhas)
    larg = max(len(l) for l in linhas)
    tam = 12.0
    if n > 12 or larg > 48:
        tam = 10.5
    if n > 17 or larg > 56:
        tam = 9.5
    if n > 21 or larg > 64:
        tam = 8.5
    return tam


# ---------------------------------------------------------------- tipos de slide

def _slide_capa(sid: str, s: dict[str, Any], deck: dict[str, Any]) -> list[dict[str, Any]]:
    eh_mlp3 = deck.get("materia_id") == "modelos_linguagem_3"
    autor_padrao = (
        "Prof. Antonio Izo Júnior  ·  C# e .NET\nAdaptado e Expandido pelo Prof. Atlas — ProjetoProfessor"
        if eh_mlp3
        else "Prof. Luiz Guilherme G. F. Spolador  ·  MULTIVIX\nAdaptado e Expandido pelo Prof. Atlas — ProjetoProfessor"
    )
    autor = deck.get("autor", autor_padrao)
    ops: list[dict[str, Any]] = [
        {"op": "set-background", "slide": sid, "color": "#FFFFFF"},
        _forma(sid, 0, 0, 22, H, VERMELHO),
        _forma(sid, 60, 108, 70, 6, VERMELHO),
        _caixa(sid, s.get("rotulo", deck.get("disciplina", "")).upper(), 60, 78, 560, 24,
               font_size=12, bold=True, color=VERMELHO),
        _caixa(sid, s["titulo"], 60, 124, 560, 120, font_size=34 if len(s["titulo"]) < 50 else 28,
               bold=True, color=PRETO, content_alignment="TOP"),
        _caixa(sid, s.get("subtitulo", ""), 60, 248, 520, 60, font_size=16, color=CINZA_TEXTO),
        _caixa(sid, autor,
               60, 330, 480, 40, font_size=10.5, color=CINZA_SUAVE),
        *_pontos(sid, 560, 250, 8, 7, passo=17, tam=6),
    ]
    return ops


def _slide_topicos(sid: str, s: dict[str, Any], base: list[dict[str, Any]], marcador: str = "•") -> list[dict[str, Any]]:
    itens = s.get("topicos", [])
    destaque = s.get("destaque")
    altura = 268 if not destaque else 212
    ops = list(base)
    ops.append(_caixa(sid, _texto_lista(itens, marcador), 54, 98, 612, altura,
                      font_size=_tamanho_lista(itens), color=CINZA_TEXTO, line_spacing=135))
    if destaque:
        ops.append(_forma(sid, 54, 318, 6, 54, VERMELHO))
        ops.append(_caixa(sid, destaque, 66, 318, 600, 54, font_size=14 if len(destaque) < 110 else 12.5,
                          bold=True, color="#7A0E12", background_color=VERMELHO_CLARO, content_alignment="MIDDLE"))
    return ops


def _slide_codigo(sid: str, s: dict[str, Any], base: list[dict[str, Any]]) -> list[dict[str, Any]]:
    codigo = s.get("codigo", "").rstrip()
    itens = s.get("topicos", [])
    ops = list(base)
    if itens:
        ops.append(_caixa(sid, _texto_lista(itens), 54, 98, 236, 278,
                          font_size=_tamanho_lista(itens, 15), color=CINZA_TEXTO, line_spacing=130))
        x, w = 302, 364
    else:
        x, w = 110, 500
    ops.append({**_forma(sid, x, 96, w, 280, FUNDO_CODIGO)})
    ops.append(_forma(sid, x, 96, 4, 280, VERMELHO))
    ops.append(_caixa(sid, codigo, x + 12, 102, w - 18, 270, font_family=FONTE_CODIGO,
                      font_size=_tamanho_codigo(codigo), color="#1F2937", line_spacing=112))
    return ops


def _slide_tabela(sid: str, s: dict[str, Any], base: list[dict[str, Any]]) -> list[dict[str, Any]]:
    cab = s["cabecalho"]
    linhas = s["linhas"]
    n_l, n_c = len(linhas) + 1, len(cab)
    nota = s.get("nota")
    alt_linha = 30 if n_l <= 6 else 26
    tid = f"{sid}_T"
    ops = list(base)
    ops.append({"op": "add-table", "slide": sid, "rows": n_l, "cols": n_c, "id": tid,
                "x": 54, "y": 98, "width": 612, "height": alt_linha * n_l})
    tam = 12 if n_c <= 4 else 10.5
    for c, txt in enumerate(cab):
        ops.append({"op": "set-table-cell", "table": tid, "row": 0, "col": c, "text": txt,
                    "bold": True, "color": "#FFFFFF", "background_color": VERMELHO, "font_size": tam,
                    "font_family": FONTE})
    for r, linha in enumerate(linhas, start=1):
        for c in range(n_c):
            txt = linha[c] if c < len(linha) else ""
            ops.append({"op": "set-table-cell", "table": tid, "row": r, "col": c, "text": txt,
                        "color": PRETO if c == 0 else CINZA_TEXTO, "bold": c == 0, "font_size": tam,
                        "font_family": FONTE, "background_color": "#FFFFFF" if r % 2 else "#F5F5F5"})
    if nota:
        ops.append(_caixa(sid, nota, 54, 340, 612, 36, font_size=12, italic=True, color=CINZA_TEXTO))
    return ops


def _slide_comparacao(sid: str, s: dict[str, Any], base: list[dict[str, Any]]) -> list[dict[str, Any]]:
    ops = list(base)
    for i, lado in enumerate((s["esquerda"], s["direita"])):
        x = 54 + i * 316
        ops.append(_caixa(sid, lado["titulo"], x, 98, 296, 40, font_size=17, bold=True, color="#FFFFFF",
                          background_color=VERMELHO if i == 0 else PRETO, alignment="CENTER",
                          content_alignment="MIDDLE"))
        ops.append(_caixa(sid, _texto_lista(lado["itens"]), x, 142, 296, 232,
                          font_size=_tamanho_lista(lado["itens"], 15), color=CINZA_TEXTO,
                          background_color="#F6F6F6", line_spacing=130))
    return ops


def _slide_destaque(sid: str, s: dict[str, Any], base: list[dict[str, Any]]) -> list[dict[str, Any]]:
    ops = list(base)
    grande = s["grande"]
    ops.append(_caixa(sid, grande, 54, 130, 612, 100, font_size=48 if len(grande) < 22 else 36,
                      bold=True, color=VERMELHO, alignment="CENTER", content_alignment="MIDDLE"))
    ops.append(_forma(sid, 320, 236, 80, 4, PRETO))
    ops.append(_caixa(sid, s.get("legenda", ""), 84, 250, 552, 100, font_size=17, color=CINZA_TEXTO,
                      alignment="CENTER"))
    return ops


def montar_batch(deck: dict[str, Any]) -> list[dict[str, Any]]:
    slides = deck["slides"]
    total = len(slides)
    rodape = deck.get("rodape", deck.get("disciplina", ""))
    ops: list[dict[str, Any]] = [
        {"op": "delete-element", "element": "i0"},
        {"op": "delete-element", "element": "i1"},
    ]
    for idx, s in enumerate(slides, start=1):
        if idx == 1:
            sid = "p"
        else:
            sid = f"S{idx}"
            ops.append({"op": "add-slide", "layout": "BLANK", "id": sid})

        tipo = s.get("tipo", "topicos")
        if tipo == "capa":
            ops.extend(_slide_capa(sid, s, deck))
        else:
            base = _moldura(sid, s["titulo"], rodape, idx, total)
            if tipo == "codigo":
                ops.extend(_slide_codigo(sid, s, base))
            elif tipo == "tabela":
                ops.extend(_slide_tabela(sid, s, base))
            elif tipo == "comparacao":
                ops.extend(_slide_comparacao(sid, s, base))
            elif tipo == "destaque":
                ops.extend(_slide_destaque(sid, s, base))
            elif tipo == "fechamento":
                ops.extend(_slide_topicos(sid, s, base, marcador="✔"))
            else:
                ops.extend(_slide_topicos(sid, s, base))

        if s.get("notas"):
            ops.append({"op": "set-notes", "slide": sid, "text": s["notas"]})
    return ops


# ---------------------------------------------------------------- pipeline

def _carregar_registro() -> dict[str, Any]:
    if REGISTRO.exists():
        try:
            return json.loads(REGISTRO.read_text(encoding="utf-8"))
        except Exception:
            return {}
    return {}


def gerar_modulo(spec_path: Path, registro: dict[str, Any]) -> dict[str, Any]:
    deck = json.loads(spec_path.read_text(encoding="utf-8"))
    modulo_id = spec_path.stem
    titulo = deck.get("titulo_deck") or deck["slides"][0]["titulo"]

    saida = _rodar(["mutate", "create", "--title", titulo])
    m = re.search(r"([A-Za-z0-9_-]{25,})", saida)
    if not m:
        raise RuntimeError(f"Não consegui ler o ID da apresentação criada: {saida}")
    pres_id = m.group(1)

    ops = montar_batch(deck)
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as tmp:
        json.dump(ops, tmp, ensure_ascii=False)
        tmp_path = tmp.name
    try:
        _rodar(["mutate", "batch", pres_id, "-f", tmp_path, "--json"])
    finally:
        Path(tmp_path).unlink(missing_ok=True)

    PASTA_PDFS.mkdir(parents=True, exist_ok=True)
    pdf_nome = f"{modulo_id}_deck.pdf"
    _rodar(["readonly", "export", pres_id, str(PASTA_PDFS / pdf_nome), "--format", "pdf"])

    info = {
        "materia_id": deck.get("materia_id", spec_path.parent.parent.name),
        "presentation_id": pres_id,
        "url": f"https://docs.google.com/presentation/d/{pres_id}/edit",
        "pdf": pdf_nome,
        "total_slides": len(deck["slides"]),
        "notas": [s.get("notas", "") for s in deck["slides"]],
        "titulos": [s.get("titulo", "") for s in deck["slides"]],
    }
    registro[modulo_id] = info
    REGISTRO.write_text(json.dumps(registro, ensure_ascii=False, indent=2), encoding="utf-8")

    # força nova renderização dos PNGs deste módulo
    pasta_png = PASTA_DADOS / "slides_renderizados" / modulo_id
    if pasta_png.exists():
        shutil.rmtree(pasta_png, ignore_errors=True)
    return info


def main(filtro: list[str]) -> None:
    registro = _carregar_registro()
    specs = sorted(PASTA_MATERIAS.glob("*/slides/*.json"))
    if filtro:
        specs = [p for p in specs if p.stem in filtro]
    for spec in specs:
        try:
            print(f"... Gerando {spec.stem} ...", flush=True)
            info = gerar_modulo(spec, registro)
            print(f"OK  {spec.stem}: {info['total_slides']} slides -> {info['url']}", flush=True)
        except Exception as exc:  # noqa: BLE001
            print(f"ERRO {spec.stem}: {exc}", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])

