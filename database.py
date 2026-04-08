from __future__ import annotations

import random
import sqlite3
from pathlib import Path
from typing import Any

from src.config import DATABASE_PATH


def get_db_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DATABASE_PATH, timeout=10)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA busy_timeout=5000")
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    schema_path = Path(__file__).with_name("schema.sql")
    with get_db_connection() as conn:
        conn.executescript(schema_path.read_text(encoding="utf-8"))


def gerar_leituras_exemplo(qtd: int = 30) -> None:
    with get_db_connection() as conn:
        for _ in range(qtd):
            conn.execute(
                """
                INSERT INTO leituras (temperatura, umidade, pressao, localizacao)
                VALUES (?, ?, ?, ?)
                """,
                (
                    round(random.uniform(19.0, 33.0), 1),
                    round(random.uniform(35.0, 92.0), 1),
                    round(random.uniform(992.0, 1024.0), 1),
                    "Lab",
                ),
            )
        conn.commit()


def garantir_dados_exemplo() -> None:
    if contar_leituras() == 0:
        gerar_leituras_exemplo()


def inserir_leitura(
    temperatura: float,
    umidade: float,
    pressao: float | None = None,
    localizacao: str = "Lab",
) -> int:
    with get_db_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO leituras (temperatura, umidade, pressao, localizacao)
            VALUES (?, ?, ?, ?)
            """,
            (temperatura, umidade, pressao, localizacao),
        )
        conn.commit()
        return int(cursor.lastrowid)


def listar_leituras(limite: int = 50, offset: int = 0) -> list[sqlite3.Row]:
    with get_db_connection() as conn:
        cursor = conn.execute(
            """
            SELECT id, temperatura, umidade, pressao, localizacao, timestamp
            FROM leituras
            ORDER BY timestamp DESC, id DESC
            LIMIT ? OFFSET ?
            """,
            (limite, offset),
        )
        return cursor.fetchall()


def contar_leituras() -> int:
    with get_db_connection() as conn:
        cursor = conn.execute("SELECT COUNT(*) AS total FROM leituras")
        return int(cursor.fetchone()["total"])


def buscar_leitura(leitura_id: int) -> sqlite3.Row | None:
    with get_db_connection() as conn:
        cursor = conn.execute(
            """
            SELECT id, temperatura, umidade, pressao, localizacao, timestamp
            FROM leituras
            WHERE id = ?
            """,
            (leitura_id,),
        )
        return cursor.fetchone()


def atualizar_leitura(leitura_id: int, dados: dict[str, Any]) -> bool:
    campos = []
    valores: list[Any] = []
    for campo in ("temperatura", "umidade", "pressao", "localizacao"):
        if campo in dados and dados[campo] is not None:
            campos.append(f"{campo} = ?")
            valores.append(dados[campo])

    if not campos:
        return False

    valores.append(leitura_id)
    with get_db_connection() as conn:
        cursor = conn.execute(
            f"UPDATE leituras SET {', '.join(campos)} WHERE id = ?",
            valores,
        )
        conn.commit()
        return cursor.rowcount > 0


def deletar_leitura(leitura_id: int) -> bool:
    with get_db_connection() as conn:
        cursor = conn.execute("DELETE FROM leituras WHERE id = ?", (leitura_id,))
        conn.commit()
        return cursor.rowcount > 0


def estatisticas() -> dict[str, Any]:
    with get_db_connection() as conn:
        cursor = conn.execute(
            """
            SELECT
                COUNT(*) AS total,
                ROUND(AVG(temperatura), 2) AS temperatura_media,
                MIN(temperatura) AS temperatura_min,
                MAX(temperatura) AS temperatura_max,
                ROUND(AVG(umidade), 2) AS umidade_media,
                MIN(umidade) AS umidade_min,
                MAX(umidade) AS umidade_max,
                ROUND(AVG(pressao), 2) AS pressao_media,
                MIN(pressao) AS pressao_min,
                MAX(pressao) AS pressao_max
            FROM leituras
            """
        )
        return dict(cursor.fetchone())
