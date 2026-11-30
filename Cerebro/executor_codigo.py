from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path
from typing import Any

_LOCK_CSHARP = threading.Lock()


def _obter_ambiente_execucao() -> dict[str, str]:
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    env["DOTNET_CLI_TELEMETRY_OPTOUT"] = "1"
    env["DOTNET_NOLOGO"] = "1"
    caminhos_extras = [
        r"C:\msys64\mingw64\bin",
        r"C:\msys64\ucrt64\bin",
        r"C:\Program Files\dotnet",
    ]
    path_atual = env.get("PATH", "")
    for extra in caminhos_extras:
        if os.path.isdir(extra) and extra.lower() not in path_atual.lower():
            path_atual = f"{extra};{path_atual}"
    env["PATH"] = path_atual
    return env


def _normalizar_codigo_c(codigo: str) -> str:
    texto = (codigo or "").strip()
    if not texto:
        return '#include <stdio.h>\nint main(void) { printf("Sem codigo para executar.\\n"); return 0; }\n'

    cabecalhos_padrao = (
        "#include <stdio.h>\n"
        "#include <stdlib.h>\n"
        "#include <string.h>\n"
        "#include <stdbool.h>\n"
    )

    tem_main = bool(re.search(r"\bmain\s*\(", texto))
    if tem_main:
        if "#include" not in texto:
            return f"{cabecalhos_padrao}\n{texto}\n"
        return texto

    # Se for um trecho de questão do simulado sem main(), envolvemos em int main(void)
    linhas = texto.splitlines()
    includes: list[str] = []
    corpo: list[str] = []
    for linha in linhas:
        if linha.strip().startswith("#include") or linha.strip().startswith("#define"):
            includes.append(linha)
        else:
            corpo.append(linha)

    bloco_includes = "\n".join(includes) if includes else cabecalhos_padrao
    if "<stdio.h>" not in bloco_includes:
        bloco_includes = cabecalhos_padrao + "\n" + bloco_includes

    corpo_str = "\n    ".join(corpo)
    return (
        f"{bloco_includes}\n\n"
        f"int main(void) {{\n"
        f"    {corpo_str}\n"
        f"    return 0;\n"
        f"}}\n"
    )


def _normalizar_codigo_csharp(codigo: str) -> str:
    texto = (codigo or "").strip()
    if not texto:
        return 'Console.WriteLine("Sem código C# para executar.");\n'

    # Remove reticências didáticas ("...") comuns em fragmentos de questões
    linhas_limpas: list[str] = []
    for linha in texto.splitlines():
        if linha.strip() == "...":
            linhas_limpas.append("// ... (trecho omitido)")
        else:
            linhas_limpas.append(linha)
    texto = "\n".join(linhas_limpas)

    tem_main = bool(re.search(r"\bMain\s*\(", texto))
    if tem_main:
        return texto

    # Verifica se o trecho contém apenas uma declaração de classe ou método estático sem top-level statement
    sem_comentarios = re.sub(r"//.*", "", texto)
    apenas_classe = bool(re.match(r"^\s*(public\s+|internal\s+)?class\s+\w+", sem_comentarios))
    apenas_metodo = bool(
        re.match(
            r"^\s*(public\s+|private\s+)?static\s+[\w<>]+\s+\w+\s*\(",
            sem_comentarios,
        )
    )

    if apenas_classe:
        nome_classe_m = re.search(r"\bclass\s+(\w+)", sem_comentarios)
        nome_classe = nome_classe_m.group(1) if nome_classe_m else "Objeto"
        if nome_classe == "Pessoa" and "Apresentar" in texto:
            return (
                'Console.WriteLine("=== Teste Automático da Classe Pessoa ===");\n'
                'Pessoa p = new Pessoa { Nome = "Ana", Idade = 21 };\n'
                "p.Apresentar();\n\n"
                f"{texto}\n"
            )
        return (
            f'Console.WriteLine("Classe \'{nome_classe}\' compilada e validada com sucesso no .NET!");\n\n'
            f"{texto}\n"
        )

    if apenas_metodo:
        nome_m = re.search(r"static\s+[\w<>]+\s+(\w+)\s*\(", sem_comentarios)
        nome_metodo = nome_m.group(1) if nome_m else "Metodo"
        return (
            f'Console.WriteLine("Método \'{nome_metodo}\' compilado com sucesso!");\n\n'
            f"{texto}\n"
        )

    return texto


def _detectar_tfm_dotnet(env: dict[str, str]) -> str:
    dotnet_bin = shutil.which("dotnet", path=env.get("PATH"))
    if not dotnet_bin:
        return "net8.0"
    try:
        proc = subprocess.run(
            [dotnet_bin, "--version"],
            capture_output=True,
            text=True,
            timeout=4,
            env=env,
        )
        versao = (proc.stdout or "").strip()
        major = versao.split(".")[0]
        if major.isdigit():
            return f"net{major}.0"
    except Exception:
        pass
    return "net8.0"


def _preparar_projeto_csharp(env: dict[str, str]) -> Path:
    pasta = Path(__file__).resolve().parent / "memoria" / ".runner_csharp"
    pasta.mkdir(parents=True, exist_ok=True)
    csproj = pasta / "RunnerCSharp.csproj"
    tfm = _detectar_tfm_dotnet(env)

    conteudo_csproj = (
        '<Project Sdk="Microsoft.NET.Sdk">\n'
        "  <PropertyGroup>\n"
        "    <OutputType>Exe</OutputType>\n"
        f"    <TargetFramework>{tfm}</TargetFramework>\n"
        "    <ImplicitUsings>enable</ImplicitUsings>\n"
        "    <Nullable>enable</Nullable>\n"
        "    <SatelliteResourceLanguages>pt-BR</SatelliteResourceLanguages>\n"
        "  </PropertyGroup>\n"
        "</Project>\n"
    )
    if not csproj.exists() or csproj.read_text(encoding="utf-8") != conteudo_csproj:
        csproj.write_text(conteudo_csproj, encoding="utf-8")
        program_cs = pasta / "Program.cs"
        if not program_cs.exists():
            program_cs.write_text('Console.WriteLine("Warmup");\n', encoding="utf-8")
        dotnet_bin = shutil.which("dotnet", path=env.get("PATH"))
        if dotnet_bin:
            subprocess.run(
                [dotnet_bin, "restore", str(csproj), "--nologo", "-v", "q"],
                capture_output=True,
                text=True,
                timeout=20,
                env=env,
            )
    return pasta


def executar_codigo_interativo(
    codigo: str,
    linguagem: str = "c",
    entrada_stdin: str = "",
    timeout_segundos: float = 8.0,
) -> dict[str, Any]:
    """Compila e executa código C (gcc), C# (.NET CLI) ou Python com proteção de tempo."""
    inicio = time.perf_counter()
    lang = (linguagem or "c").strip().lower()
    env = _obter_ambiente_execucao()

    if lang in ("c", "cpp"):
        gcc_bin = shutil.which("gcc", path=env.get("PATH"))
        if not gcc_bin:
            return {
                "sucesso": False,
                "linguagem": "C (GCC)",
                "compilador": "gcc não encontrado",
                "stdout": "",
                "stderr": "Compilador GCC não encontrado no PATH do sistema.",
                "codigo_saida": -1,
                "tempo_ms": int((time.perf_counter() - inicio) * 1000),
            }

        codigo_final = _normalizar_codigo_c(codigo)
        stdin_real = entrada_stdin
        if not stdin_real and "scanf" in codigo_final:
            stdin_real = "7\n8\n10\n"

        pasta_c = Path(__file__).resolve().parent / "memoria" / ".runner_c"
        pasta_c.mkdir(parents=True, exist_ok=True)
        arq_c = pasta_c / "main.c"
        arq_exe = pasta_c / ("main.exe" if os.name == "nt" else "main")
        arq_c.write_text(codigo_final, encoding="utf-8")

        try:
            comp = subprocess.run(
                [gcc_bin, "-O0", "-Wall", "-Wno-unused-variable", str(arq_c), "-o", str(arq_exe)],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=max(timeout_segundos, 15.0),
                env=env,
            )
        except subprocess.TimeoutExpired:
            return {
                "sucesso": False,
                "linguagem": "C (GCC MinGW-w64)",
                "compilador": "gcc",
                "stdout": "",
                "stderr": "Tempo limite excedido durante a compilação C.",
                "codigo_saida": -1,
                "tempo_ms": int((time.perf_counter() - inicio) * 1000),
            }

        if comp.returncode != 0:
            return {
                "sucesso": False,
                "linguagem": "C (GCC MinGW-w64)",
                "compilador": "gcc",
                "stdout": comp.stdout or "",
                "stderr": comp.stderr or "Erro de compilação em C.",
                "codigo_saida": comp.returncode,
                "tempo_ms": int((time.perf_counter() - inicio) * 1000),
            }

        try:
            exec_proc = subprocess.run(
                [str(arq_exe)],
                input=stdin_real,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=timeout_segundos,
                env=env,
            )
            return {
                "sucesso": exec_proc.returncode == 0,
                "linguagem": "C (GCC MinGW-w64)",
                "compilador": "gcc",
                "stdout": exec_proc.stdout or "",
                "stderr": (comp.stderr or "") + (exec_proc.stderr or ""),
                "codigo_saida": exec_proc.returncode,
                "tempo_ms": int((time.perf_counter() - inicio) * 1000),
            }
        except subprocess.TimeoutExpired:
            return {
                "sucesso": False,
                "linguagem": "C (GCC MinGW-w64)",
                "compilador": "gcc",
                "stdout": "",
                "stderr": f"Execução interrompida após {timeout_segundos:.0f}s (possível loop infinito ou espera de entrada).",
                "codigo_saida": -1,
                "tempo_ms": int((time.perf_counter() - inicio) * 1000),
            }

    if lang in ("csharp", "cs", "dotnet", "c#"):
        dotnet_bin = shutil.which("dotnet", path=env.get("PATH"))
        if not dotnet_bin:
            return {
                "sucesso": False,
                "linguagem": "C# (.NET)",
                "compilador": "dotnet não encontrado",
                "stdout": "",
                "stderr": "SDK do .NET (dotnet) não encontrado no PATH.",
                "codigo_saida": -1,
                "tempo_ms": int((time.perf_counter() - inicio) * 1000),
            }

        codigo_final = _normalizar_codigo_csharp(codigo)
        stdin_real = entrada_stdin
        if not stdin_real and "Console.ReadLine" in codigo_final:
            stdin_real = "7\n8\n1\nEstudar C# e .NET\n0\n"

        with _LOCK_CSHARP:
            pasta_proj = _preparar_projeto_csharp(env)
            arq_cs = pasta_proj / "Program.cs"
            arq_cs.write_text(codigo_final, encoding="utf-8")
            assets_ok = (pasta_proj / "obj" / "project.assets.json").exists()
            cmd_dotnet = [
                dotnet_bin,
                "run",
                "--project",
                str(pasta_proj / "RunnerCSharp.csproj"),
                "--nologo",
            ]
            if assets_ok:
                cmd_dotnet.append("--no-restore")

            try:
                exec_proc = subprocess.run(
                    cmd_dotnet,
                    input=stdin_real,
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    timeout=max(timeout_segundos, 20.0),
                    env=env,
                )
                return {
                    "sucesso": exec_proc.returncode == 0,
                    "linguagem": "C# (.NET SDK)",
                    "compilador": "dotnet run",
                    "stdout": exec_proc.stdout or "",
                    "stderr": exec_proc.stderr or "",
                    "codigo_saida": exec_proc.returncode,
                    "tempo_ms": int((time.perf_counter() - inicio) * 1000),
                }
            except subprocess.TimeoutExpired:
                return {
                    "sucesso": False,
                    "linguagem": "C# (.NET SDK)",
                    "compilador": "dotnet run",
                    "stdout": "",
                    "stderr": "Execução C# interrompida por limite de tempo (verifique loops while/for ou Console.ReadLine).",
                    "codigo_saida": -1,
                    "tempo_ms": int((time.perf_counter() - inicio) * 1000),
                }

    # Fallback / Python (usado nos simuladores de Redes de Computadores 1)
    with tempfile.TemporaryDirectory(prefix="prof_py_") as tmpdir:
        arq_py = Path(tmpdir) / "simulador.py"
        arq_py.write_text(codigo or "print('Sem código')", encoding="utf-8")
        try:
            exec_proc = subprocess.run(
                [sys.executable, "-I", str(arq_py)],
                input=entrada_stdin,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=timeout_segundos,
                env=env,
            )
            return {
                "sucesso": exec_proc.returncode == 0,
                "linguagem": "Python 3",
                "compilador": "python",
                "stdout": exec_proc.stdout or "",
                "stderr": exec_proc.stderr or "",
                "codigo_saida": exec_proc.returncode,
                "tempo_ms": int((time.perf_counter() - inicio) * 1000),
            }
        except subprocess.TimeoutExpired:
            return {
                "sucesso": False,
                "linguagem": "Python 3",
                "compilador": "python",
                "stdout": "",
                "stderr": f"Execução Python interrompida após {timeout_segundos:.0f}s.",
                "codigo_saida": -1,
                "tempo_ms": int((time.perf_counter() - inicio) * 1000),
            }
