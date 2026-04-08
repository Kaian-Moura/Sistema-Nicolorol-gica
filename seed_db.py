from __future__ import annotations

import random
import sys
from pathlib import Path

if __package__ in (None, ""):
    sys.path.append(str(Path(__file__).resolve().parent.parent))

from src.database import init_db, inserir_leitura


def seed(qtd: int = 30) -> None:
    init_db()
    for _ in range(qtd):
        inserir_leitura(
            round(random.uniform(19.0, 33.0), 1),
            round(random.uniform(35.0, 92.0), 1),
            round(random.uniform(992.0, 1024.0), 1),
        )


if __name__ == "__main__":
    seed()
