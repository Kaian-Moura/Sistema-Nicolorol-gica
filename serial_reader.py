from __future__ import annotations

import json
import os
import random
import time
import sys
from pathlib import Path

if __package__ in (None, ""):
    sys.path.append(str(Path(__file__).resolve().parent.parent))

import requests
import serial

from src.config import API_URL, SERIAL_BAUDRATE, SERIAL_PORT


def _gerar_leitura_simulada() -> dict[str, float]:
    return {
        "temperatura": round(random.uniform(18.0, 33.5), 1),
        "umidade": round(random.uniform(35.0, 90.0), 1),
        "pressao": round(random.uniform(990.0, 1024.0), 1),
    }


def ler_serial() -> None:
    porta = os.getenv("SERIAL_PORT", SERIAL_PORT)
    baudrate = int(os.getenv("SERIAL_BAUDRATE", str(SERIAL_BAUDRATE)))
    url = os.getenv("API_URL", API_URL)
    simular = os.getenv("SIMULAR_SERIAL", "0") == "1"

    if simular:
        while True:
            dados = _gerar_leitura_simulada()
            try:
                resposta = requests.post(url, json=dados, timeout=10)
                print(f"Enviado: {dados} -> {resposta.status_code}")
            except requests.RequestException as exc:
                print(f"Falha ao enviar leitura simulada: {exc}")
            time.sleep(5)

    try:
        with serial.Serial(porta, baudrate, timeout=2) as ser:
            while True:
                linha = ser.readline().decode("utf-8", errors="ignore").strip()
                if linha:
                    try:
                        dados = json.loads(linha)
                        resposta = requests.post(url, json=dados, timeout=10)
                        print(f"Enviado: {dados} -> {resposta.status_code}")
                    except json.JSONDecodeError:
                        print(f"Linha inválida: {linha}")
                    except requests.RequestException as exc:
                        print(f"Falha ao enviar leitura: {exc}")
                time.sleep(0.1)
    except serial.SerialException as exc:
        print(f"Erro na porta serial ({porta}): {exc}")
        print("Iniciando modo de simulação por falta de conexão serial.")
        os.environ["SIMULAR_SERIAL"] = "1"
        ler_serial()


if __name__ == "__main__":
    ler_serial()
