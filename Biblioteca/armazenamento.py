from __future__ import annotations

import json
import math
import re
import sqlite3
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from Biblioteca.base import DocumentoBiblioteca, ResultadoBusca


def similaridade_cosseno(vec_a: list[float], vec_b: list[float]) -> float:
    """Calcula similaridade de cosseno em Python puro, segura contra vetores vazios."""
    if not vec_a or not vec_b or len(vec_a) != len(vec_b):
        return 0.0
    produto = sum(a * b for a, b in zip(vec_a, vec_b))
    norma_a = math.sqrt(sum(a * a for a in vec_a))
    norma_b = math.sqrt(sum(b * b for b in vec_b))
    if norma_a == 0.0 or norma_b == 0.0:
        return 0.0
    return max(0.0, min(1.0, produto / (norma_a * norma_b)))


def _sanitizar_termos_fts(query: str) -> list[str]:
    """Extrai tokens alfanuméricos limpos para consulta FTS5 segura."""
    tokens = re.findall(r"[0-9A-Za-zÀ-ÖØ-öø-ÿ_]+", query.lower())
    stopwords = {"a", "o", "as", "os", "de", "da", "do", "das", "dos", "e", "em", "um", "uma", "que", "como", "para", "por", "com"}
    filtrados = [t for t in tokens if len(t) >= 2 and t not in stopwords]
    if not filtrados:
        filtrados = [t for t in tokens if len(t) >= 1]
    return filtrados[:12]


def _recortar_trecho(conteudo: str, query: str, tamanho: int = 380) -> str:
    """Seleciona o trecho do conteúdo mais próximo aos termos pesquisados."""
    texto = re.sub(r"\s+", " ", conteudo).strip()
    if len(texto) <= tamanho:
        return texto

    termos = _sanitizar_termos_fts(query)
    texto_lower = texto.lower()
    melhor_pos = 0
    for termo in termos:
        pos = texto_lower.find(termo)
        if pos != -1:
            melhor_pos = max(0, pos - 90)
            break

    recorte = texto[melhor_pos : melhor_pos + tamanho].strip()
    if melhor_pos > 0:
        recorte = "..." + recorte
    if melhor_pos + tamanho < len(texto):
        recorte = recorte + "..."
    return recorte


class ArmazenamentoBiblioteca:
    """Persistência SQLite com índice FTS5 e suporte a busca vetorial híbrida."""

    def __init__(self, db_path: Optional[Path] = None) -> None:
        padrao = Path(__file__).resolve().parent / "dados" / "biblioteca.db"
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
                CREATE TABLE IF NOT EXISTS documentos (
                    id TEXT PRIMARY KEY,
                    titulo TEXT NOT NULL,
                    conteudo TEXT NOT NULL,
                    resumo TEXT NOT NULL DEFAULT '',
                    fonte TEXT NOT NULL,
                    url TEXT NOT NULL DEFAULT '',
                    confianca REAL NOT NULL DEFAULT 0.85,
                    materia_id TEXT,
                    metadados_json TEXT NOT NULL DEFAULT '{}',
                    embedding_json TEXT,
                    atualizado_em TEXT NOT NULL
                );
                """
            )
            conn.execute(
                """
                CREATE VIRTUAL TABLE IF NOT EXISTS documentos_fts USING fts5(
                    id UNINDEXED,
                    titulo,
                    conteudo,
                    resumo,
                    fonte UNINDEXED,
                    materia_id UNINDEXED,
                    tokenize='unicode61 remove_diacritics 2'
                );
                """
            )
            conn.commit()

    def limpar_fonte(self, fonte: str) -> None:
        """Remove todos os documentos de uma fonte específica antes de reindexar."""
        with self._lock, self._conectar() as conn:
            conn.execute("DELETE FROM documentos WHERE fonte = ?", (fonte,))
            conn.execute("DELETE FROM documentos_fts WHERE fonte = ?", (fonte,))
            conn.commit()

    def upsert_documento(
        self,
        doc: DocumentoBiblioteca,
        embedding: Optional[list[float]] = None,
    ) -> None:
        """Insere ou atualiza documento e sincroniza a tabela FTS5."""
        agora = datetime.now(timezone.utc).isoformat()
        metadados_json = json.dumps(doc.metadados, ensure_ascii=False)
        embedding_json = json.dumps(embedding) if embedding is not None else None

        with self._lock, self._conectar() as conn:
            if embedding_json is None:
                existente = conn.execute(
                    "SELECT embedding_json FROM documentos WHERE id = ?", (doc.id,)
                ).fetchone()
                if existente and existente["embedding_json"]:
                    embedding_json = existente["embedding_json"]

            conn.execute(
                """
                INSERT INTO documentos (
                    id, titulo, conteudo, resumo, fonte, url,
                    confianca, materia_id, metadados_json, embedding_json, atualizado_em
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                    titulo = excluded.titulo,
                    conteudo = excluded.conteudo,
                    resumo = excluded.resumo,
                    fonte = excluded.fonte,
                    url = excluded.url,
                    confianca = excluded.confianca,
                    materia_id = excluded.materia_id,
                    metadados_json = excluded.metadados_json,
                    embedding_json = COALESCE(excluded.embedding_json, documentos.embedding_json),
                    atualizado_em = excluded.atualizado_em;
                """,
                (
                    doc.id,
                    doc.titulo,
                    doc.conteudo,
                    doc.resumo,
                    doc.fonte,
                    doc.url,
                    doc.confianca,
                    doc.materia_id,
                    metadados_json,
                    embedding_json,
                    agora,
                ),
            )
            conn.execute("DELETE FROM documentos_fts WHERE id = ?", (doc.id,))
            conn.execute(
                """
                INSERT INTO documentos_fts (id, titulo, conteudo, resumo, fonte, materia_id)
                VALUES (?, ?, ?, ?, ?, ?);
                """,
                (
                    doc.id,
                    doc.titulo,
                    doc.conteudo,
                    doc.resumo,
                    doc.fonte,
                    doc.materia_id or "",
                ),
            )
            conn.commit()

    def atualizar_embedding(self, doc_id: str, embedding: list[float]) -> None:
        """Grava vetor de embedding para um documento já armazenado."""
        with self._lock, self._conectar() as conn:
            conn.execute(
                "UPDATE documentos SET embedding_json = ? WHERE id = ?",
                (json.dumps(embedding), doc_id),
            )
            conn.commit()

    def _row_para_doc(self, row: sqlite3.Row) -> DocumentoBiblioteca:
        return DocumentoBiblioteca(
            id=row["id"],
            titulo=row["titulo"],
            conteudo=row["conteudo"],
            resumo=row["resumo"],
            fonte=row["fonte"],
            url=row["url"],
            confianca=float(row["confianca"]),
            materia_id=row["materia_id"],
            metadados=json.loads(row["metadados_json"] or "{}"),
        )

    def contar_por_fonte(self) -> dict[str, int]:
        """Retorna quantidade de documentos indexados agrupados por fonte."""
        with self._lock, self._conectar() as conn:
            rows = conn.execute(
                "SELECT fonte, COUNT(*) as total FROM documentos GROUP BY fonte"
            ).fetchall()
            return {row["fonte"]: int(row["total"]) for row in rows}

    def listar_sem_embedding(self, materia_id: Optional[str] = None, limite: int = 50) -> list[DocumentoBiblioteca]:
        """Lista documentos que ainda não possuem vetor de embedding salvo."""
        with self._lock, self._conectar() as conn:
            sql = "SELECT * FROM documentos WHERE embedding_json IS NULL"
            params: list[object] = []
            if materia_id:
                sql += " AND (materia_id = ? OR materia_id IS NULL)"
                params.append(materia_id)
            sql += " LIMIT ?"
            params.append(limite)
            rows = conn.execute(sql, params).fetchall()
            return [self._row_para_doc(r) for r in rows]

    def buscar_hibrido(
        self,
        query: str,
        query_embedding: Optional[list[float]] = None,
        materia_id: Optional[str] = None,
        fontes: Optional[list[str]] = None,
        limite: int = 6,
    ) -> list[ResultadoBusca]:
        """Combina busca textual FTS5 (BM25) com similaridade vetorial por cosseno."""
        termos = _sanitizar_termos_fts(query)
        scores_fts: dict[str, float] = {}
        candidatos: dict[str, sqlite3.Row] = {}

        with self._lock, self._conectar() as conn:
            if termos:
                match_expr = " OR ".join(f'"{t}"*' for t in termos)
                sql_fts = """
                    SELECT d.*, bm25(documentos_fts, 3.0, 1.0, 1.8) AS rank_bm25
                    FROM documentos_fts
                    JOIN documentos d ON d.id = documentos_fts.id
                    WHERE documentos_fts MATCH ?
                """
                params: list[object] = [match_expr]
                if materia_id:
                    sql_fts += " AND (d.materia_id = ? OR d.materia_id IS NULL)"
                    params.append(materia_id)
                if fontes:
                    placeholders = ",".join("?" for _ in fontes)
                    sql_fts += f" AND d.fonte IN ({placeholders})"
                    params.extend(fontes)
                sql_fts += " ORDER BY rank_bm25 LIMIT ?"
                params.append(max(limite * 4, 20))

                for row in conn.execute(sql_fts, params).fetchall():
                    doc_id = row["id"]
                    candidatos[doc_id] = row
                    # bm25 do SQLite FTS5 retorna valores negativos (quanto menor, melhor)
                    bruto = abs(float(row["rank_bm25"]))
                    scores_fts[doc_id] = bruto / (1.0 + bruto)

            if query_embedding is not None or not candidatos:
                sql_all = "SELECT * FROM documentos WHERE 1=1"
                params_all: list[object] = []
                if materia_id:
                    sql_all += " AND (materia_id = ? OR materia_id IS NULL)"
                    params_all.append(materia_id)
                if fontes:
                    placeholders = ",".join("?" for _ in fontes)
                    sql_all += f" AND fonte IN ({placeholders})"
                    params_all.extend(fontes)
                sql_all += " ORDER BY confianca DESC, atualizado_em DESC LIMIT 120"
                for row in conn.execute(sql_all, params_all).fetchall():
                    candidatos.setdefault(row["id"], row)

        resultados: list[ResultadoBusca] = []
        termos_set = set(termos)
        for doc_id, row in candidatos.items():
            doc = self._row_para_doc(row)
            score_bm25 = scores_fts.get(doc_id, 0.0)

            score_vec = 0.0
            if query_embedding is not None and row["embedding_json"]:
                emb = json.loads(row["embedding_json"])
                score_vec = similaridade_cosseno(query_embedding, emb)

            titulo_lower = doc.titulo.lower()
            bonus_titulo = 0.12 if any(t in titulo_lower for t in termos_set) else 0.0
            bonus_materia = 0.08 if materia_id and doc.materia_id == materia_id else 0.0

            if query_embedding is not None and row["embedding_json"]:
                score_final = (0.45 * score_bm25) + (0.45 * score_vec) + (0.10 * doc.confianca) + bonus_titulo + bonus_materia
            else:
                score_final = (0.75 * score_bm25) + (0.15 * doc.confianca) + bonus_titulo + bonus_materia

            # Quando há termos pesquisados mas nenhum casou no texto nem vetor forte
            if termos and score_bm25 == 0.0 and score_vec < 0.25 and bonus_titulo == 0.0:
                continue

            resultados.append(
                ResultadoBusca(
                    documento=doc,
                    score=round(score_final, 4),
                    trecho=_recortar_trecho(doc.conteudo, query),
                )
            )

        resultados.sort(key=lambda r: r.score, reverse=True)
        return resultados[:limite]

