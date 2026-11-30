from __future__ import annotations

import json
import sqlite3
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

from Cerebro.modelos import LousaConteudo


class MemoriaSala:
    """Persistência local de diálogos, quadros da lousa e progresso por disciplina."""

    def __init__(self, db_path: Optional[Path] = None) -> None:
        padrao = Path(__file__).resolve().parent / "memoria" / "sessoes.db"
        self.db_path = Path(db_path) if db_path else padrao
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        self._inicializar_esquema()

    def _conectar(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        return conn

    def _inicializar_esquema(self) -> None:
        with self._lock, self._conectar() as conn:
            conn.execute("PRAGMA journal_mode=WAL;")
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS mensagens (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    sessao_id TEXT NOT NULL,
                    materia_id TEXT NOT NULL,
                    modulo_id TEXT,
                    role TEXT NOT NULL,
                    conteudo TEXT NOT NULL,
                    expressao TEXT DEFAULT 'explicando',
                    provedor TEXT DEFAULT '',
                    modelo TEXT DEFAULT '',
                    fontes_json TEXT DEFAULT '[]',
                    sugestoes_json TEXT DEFAULT '[]',
                    criado_em TEXT NOT NULL
                );
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS quadros_lousa (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    sessao_id TEXT NOT NULL,
                    materia_id TEXT NOT NULL,
                    modulo_id TEXT,
                    lousa_json TEXT NOT NULL,
                    criado_em TEXT NOT NULL
                );
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS progresso (
                    sessao_id TEXT NOT NULL,
                    materia_id TEXT NOT NULL,
                    modulo_id TEXT NOT NULL,
                    visitado INTEGER NOT NULL DEFAULT 0,
                    quizzes_tentados INTEGER NOT NULL DEFAULT 0,
                    quizzes_acertos INTEGER NOT NULL DEFAULT 0,
                    atualizado_em TEXT NOT NULL,
                    PRIMARY KEY (sessao_id, materia_id, modulo_id)
                );
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS historico_simulados (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    sessao_id TEXT NOT NULL,
                    materia_id TEXT NOT NULL,
                    modo TEXT NOT NULL DEFAULT 'prova',
                    acertos INTEGER NOT NULL,
                    total_questoes INTEGER NOT NULL,
                    nota_10 REAL NOT NULL,
                    percentual INTEGER NOT NULL,
                    tempo_segundos INTEGER NOT NULL DEFAULT 0,
                    temas_revisar_json TEXT DEFAULT '[]',
                    criado_em TEXT NOT NULL
                );
                """
            )
            conn.commit()

    def registrar_mensagem(
        self,
        sessao_id: str,
        materia_id: str,
        role: str,
        conteudo: str,
        modulo_id: Optional[str] = None,
        expressao: str = "explicando",
        provedor: str = "",
        modelo: str = "",
        fontes: Optional[list[dict[str, Any]]] = None,
        sugestoes: Optional[list[str]] = None,
    ) -> int:
        agora = datetime.now(timezone.utc).isoformat()
        with self._lock, self._conectar() as conn:
            cur = conn.execute(
                """
                INSERT INTO mensagens (
                    sessao_id, materia_id, modulo_id, role, conteudo,
                    expressao, provedor, modelo, fontes_json, sugestoes_json, criado_em
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    sessao_id,
                    materia_id,
                    modulo_id,
                    role,
                    conteudo,
                    expressao,
                    provedor,
                    modelo,
                    json.dumps(fontes or [], ensure_ascii=False),
                    json.dumps(sugestoes or [], ensure_ascii=False),
                    agora,
                ),
            )
            conn.commit()
            return int(cur.lastrowid or 0)

    def obter_mensagens(
        self, sessao_id: str, materia_id: str, limite: int = 60
    ) -> list[dict[str, Any]]:
        with self._lock, self._conectar() as conn:
            rows = conn.execute(
                """
                SELECT * FROM (
                    SELECT * FROM mensagens
                    WHERE sessao_id = ? AND materia_id = ?
                    ORDER BY id DESC LIMIT ?
                ) ORDER BY id ASC
                """,
                (sessao_id, materia_id, limite),
            ).fetchall()
        return [
            {
                "id": row["id"],
                "role": row["role"],
                "content": row["conteudo"],
                "modulo_id": row["modulo_id"],
                "expressao": row["expressao"],
                "provedor": row["provedor"],
                "modelo": row["modelo"],
                "fontes": json.loads(row["fontes_json"] or "[]"),
                "sugestoes": json.loads(row["sugestoes_json"] or "[]"),
                "criado_em": row["criado_em"],
            }
            for row in rows
        ]

    def registrar_quadro(
        self,
        sessao_id: str,
        materia_id: str,
        lousa: LousaConteudo,
        modulo_id: Optional[str] = None,
    ) -> int:
        agora = datetime.now(timezone.utc).isoformat()
        with self._lock, self._conectar() as conn:
            cur = conn.execute(
                """
                INSERT INTO quadros_lousa (sessao_id, materia_id, modulo_id, lousa_json, criado_em)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    sessao_id,
                    materia_id,
                    modulo_id,
                    lousa.model_dump_json(),
                    agora,
                ),
            )
            conn.commit()
            return int(cur.lastrowid or 0)

    def obter_quadros(
        self, sessao_id: str, materia_id: str, limite: int = 30
    ) -> list[dict[str, Any]]:
        with self._lock, self._conectar() as conn:
            rows = conn.execute(
                """
                SELECT * FROM (
                    SELECT * FROM quadros_lousa
                    WHERE sessao_id = ? AND materia_id = ?
                    ORDER BY id DESC LIMIT ?
                ) ORDER BY id ASC
                """,
                (sessao_id, materia_id, limite),
            ).fetchall()
        return [
            {
                "id": row["id"],
                "modulo_id": row["modulo_id"],
                "lousa": json.loads(row["lousa_json"]),
                "criado_em": row["criado_em"],
            }
            for row in rows
        ]

    def limpar_materia(self, sessao_id: str, materia_id: str) -> None:
        with self._lock, self._conectar() as conn:
            conn.execute(
                "DELETE FROM mensagens WHERE sessao_id = ? AND materia_id = ?",
                (sessao_id, materia_id),
            )
            conn.execute(
                "DELETE FROM quadros_lousa WHERE sessao_id = ? AND materia_id = ?",
                (sessao_id, materia_id),
            )
            conn.commit()

    def registrar_visita_modulo(
        self, sessao_id: str, materia_id: str, modulo_id: str
    ) -> None:
        agora = datetime.now(timezone.utc).isoformat()
        with self._lock, self._conectar() as conn:
            conn.execute(
                """
                INSERT INTO progresso (sessao_id, materia_id, modulo_id, visitado, atualizado_em)
                VALUES (?, ?, ?, 1, ?)
                ON CONFLICT(sessao_id, materia_id, modulo_id) DO UPDATE SET
                    visitado = 1,
                    atualizado_em = excluded.atualizado_em
                """,
                (sessao_id, materia_id, modulo_id, agora),
            )
            conn.commit()

    def registrar_quiz(
        self,
        sessao_id: str,
        materia_id: str,
        modulo_id: str,
        acertou: bool,
    ) -> dict[str, Any]:
        agora = datetime.now(timezone.utc).isoformat()
        inc_acerto = 1 if acertou else 0
        with self._lock, self._conectar() as conn:
            conn.execute(
                """
                INSERT INTO progresso (
                    sessao_id, materia_id, modulo_id, visitado,
                    quizzes_tentados, quizzes_acertos, atualizado_em
                ) VALUES (?, ?, ?, 1, 1, ?, ?)
                ON CONFLICT(sessao_id, materia_id, modulo_id) DO UPDATE SET
                    visitado = 1,
                    quizzes_tentados = progresso.quizzes_tentados + 1,
                    quizzes_acertos = progresso.quizzes_acertos + ?,
                    atualizado_em = excluded.atualizado_em
                """,
                (sessao_id, materia_id, modulo_id, inc_acerto, agora, inc_acerto),
            )
            conn.commit()
        return self.obter_progresso_materia(sessao_id, materia_id)

    def obter_progresso_materia(self, sessao_id: str, materia_id: str) -> dict[str, Any]:
        with self._lock, self._conectar() as conn:
            rows = conn.execute(
                """
                SELECT modulo_id, visitado, quizzes_tentados, quizzes_acertos
                FROM progresso
                WHERE sessao_id = ? AND materia_id = ?
                """,
                (sessao_id, materia_id),
            ).fetchall()

        modulos_visitados = [r["modulo_id"] for r in rows if r["visitado"]]
        tentados = sum(int(r["quizzes_tentados"]) for r in rows)
        acertos = sum(int(r["quizzes_acertos"]) for r in rows)
        return {
            "materia_id": materia_id,
            "modulos_visitados": modulos_visitados,
            "quizzes_tentados": tentados,
            "quizzes_acertos": acertos,
        }

    def registrar_resultado_simulado(
        self,
        sessao_id: str,
        materia_id: str,
        modo: str,
        acertos: int,
        total_questoes: int,
        tempo_segundos: int,
        temas_revisar: Optional[list[str]] = None,
    ) -> dict[str, Any]:
        agora = datetime.now(timezone.utc).isoformat()
        total = max(1, int(total_questoes))
        acertos_val = max(0, min(int(acertos), total))
        nota_10 = round((acertos_val / total) * 10.0, 1)
        percentual = int(round((acertos_val / total) * 100))
        temas_lista = temas_revisar or []

        with self._lock, self._conectar() as conn:
            cur = conn.execute(
                """
                INSERT INTO historico_simulados (
                    sessao_id, materia_id, modo, acertos, total_questoes,
                    nota_10, percentual, tempo_segundos, temas_revisar_json, criado_em
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    sessao_id,
                    materia_id,
                    modo,
                    acertos_val,
                    total,
                    nota_10,
                    percentual,
                    max(0, int(tempo_segundos)),
                    json.dumps(temas_lista, ensure_ascii=False),
                    agora,
                ),
            )
            conn.commit()
            novo_id = int(cur.lastrowid or 0)

        return {
            "id": novo_id,
            "sessao_id": sessao_id,
            "materia_id": materia_id,
            "modo": modo,
            "acertos": acertos_val,
            "total_questoes": total,
            "nota_10": nota_10,
            "percentual": percentual,
            "tempo_segundos": max(0, int(tempo_segundos)),
            "temas_revisar": temas_lista,
            "criado_em": agora,
        }

    def obter_historico_simulados(
        self, sessao_id: str, materia_id: str, limite: int = 20
    ) -> list[dict[str, Any]]:
        with self._lock, self._conectar() as conn:
            rows = conn.execute(
                """
                SELECT * FROM historico_simulados
                WHERE sessao_id = ? AND materia_id = ?
                ORDER BY id DESC LIMIT ?
                """,
                (sessao_id, materia_id, limite),
            ).fetchall()
        return [
            {
                "id": row["id"],
                "modo": row["modo"],
                "acertos": row["acertos"],
                "total_questoes": row["total_questoes"],
                "nota_10": row["nota_10"],
                "percentual": row["percentual"],
                "tempo_segundos": row["tempo_segundos"],
                "temas_revisar": json.loads(row["temas_revisar_json"] or "[]"),
                "criado_em": row["criado_em"],
            }
            for row in rows
        ]


