from __future__ import annotations

import os
import sys
from pathlib import Path

if __package__ in (None, ""):
    sys.path.append(str(Path(__file__).resolve().parent.parent))

from flask import Flask, jsonify, render_template, request, url_for

from src.config import DEFAULT_LIMIT
from src.database import (
    buscar_leitura,
    contar_leituras,
    deletar_leitura,
    garantir_dados_exemplo,
    init_db,
    inserir_leitura,
    listar_leituras,
    atualizar_leitura,
    estatisticas as obter_estatisticas,
)


PROJECT_ROOT = Path(__file__).resolve().parent
app = Flask(
    __name__,
    template_folder=str(PROJECT_ROOT / "templates"),
    static_folder=str(PROJECT_ROOT / "static"),
)


def _row_to_dict(row):
    return dict(row) if row is not None else None


def _prefere_json() -> bool:
    return request.args.get("formato") == "json" or request.accept_mimetypes.best == "application/json"


def _normalizar_float(valor, campo):
    if valor is None or valor == "":
        return None
    try:
        return float(valor)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"Campo {campo} inválido") from exc


def _payload_request() -> dict:
    dados = request.get_json(silent=True)
    if dados is None:
        dados = request.form.to_dict()
    return dados


@app.before_request
def _garantir_banco() -> None:
    init_db()


@app.route("/")
def index():
    leituras = listar_leituras(limite=10)
    leituras_dicts = [dict(item) for item in leituras]
    estat = obter_estatisticas()
    total = contar_leituras()
    if _prefere_json():
        return jsonify(
            {
                "total": total,
                "estatisticas": estat,
                "leituras": leituras_dicts,
            }
        )
    return render_template("index.html", leituras=leituras_dicts, estatisticas=estat, total=total)


@app.route("/leituras", methods=["GET", "POST"])
def leituras():
    if request.method == "POST":
        dados = _payload_request()
        if not dados:
            return jsonify({"erro": "JSON inválido"}), 400
        try:
            temperatura = _normalizar_float(dados.get("temperatura"), "temperatura")
            umidade = _normalizar_float(dados.get("umidade"), "umidade")
            pressao = _normalizar_float(dados.get("pressao"), "pressao")
        except ValueError as exc:
            return jsonify({"erro": str(exc)}), 400
        if temperatura is None or umidade is None:
            return jsonify({"erro": "Temperatura e umidade são obrigatórias"}), 400
        leitura_id = inserir_leitura(
            temperatura,
            umidade,
            pressao,
            dados.get("localizacao", "Lab"),
        )
        resposta = {"id": leitura_id, "status": "criado"}
        return jsonify(resposta), 201

    pagina = max(int(request.args.get("pagina", 1)), 1)
    limite = max(int(request.args.get("limite", DEFAULT_LIMIT)), 1)
    offset = (pagina - 1) * limite
    itens = listar_leituras(limite=limite, offset=offset)
    total = contar_leituras()

    if _prefere_json():
        return jsonify(
            {
                "pagina": pagina,
                "limite": limite,
                "total": total,
                "leituras": [dict(item) for item in itens],
            }
        )

    total_paginas = max((total + limite - 1) // limite, 1)
    return render_template(
        "historico.html",
        leituras=itens,
        pagina=pagina,
        limite=limite,
        total=total,
        total_paginas=total_paginas,
    )


@app.route("/leituras/<int:leitura_id>", methods=["GET", "PUT", "DELETE"])
def leitura_detalhe(leitura_id: int):
    leitura = buscar_leitura(leitura_id)
    if leitura is None:
        return jsonify({"erro": "Leitura não encontrada"}), 404

    if request.method == "DELETE":
        if deletar_leitura(leitura_id):
            return jsonify({"status": "removido"})
        return jsonify({"erro": "Não foi possível remover"}), 400

    if request.method == "PUT":
        dados = _payload_request()
        if not dados:
            return jsonify({"erro": "JSON inválido"}), 400
        payload = {}
        try:
            if "temperatura" in dados:
                payload["temperatura"] = _normalizar_float(dados.get("temperatura"), "temperatura")
            if "umidade" in dados:
                payload["umidade"] = _normalizar_float(dados.get("umidade"), "umidade")
            if "pressao" in dados:
                payload["pressao"] = _normalizar_float(dados.get("pressao"), "pressao")
        except ValueError as exc:
            return jsonify({"erro": str(exc)}), 400
        if "localizacao" in dados:
            payload["localizacao"] = dados.get("localizacao")
        if atualizar_leitura(leitura_id, payload):
            atualizado = buscar_leitura(leitura_id)
            return jsonify({"status": "atualizado", "leitura": _row_to_dict(atualizado)})
        return jsonify({"erro": "Nenhum campo atualizado"}), 400

    if _prefere_json():
        return jsonify(_row_to_dict(leitura))

    return render_template("detalhe.html", leitura=leitura)


@app.route("/api/estatisticas")
def api_estatisticas():
    estat = obter_estatisticas()
    if _prefere_json():
        return jsonify(estat)
    return jsonify(estat)


@app.route("/api/leituras")
def api_leituras():
    leituras = listar_leituras(limite=max(int(request.args.get("limite", 10)), 1))
    return jsonify([dict(item) for item in leituras])


@app.route("/editar/<int:leitura_id>")
def editar(leitura_id: int):
    leitura = buscar_leitura(leitura_id)
    if leitura is None:
        return jsonify({"erro": "Leitura não encontrada"}), 404
    return render_template("editar.html", leitura=leitura)


@app.route("/api/leituras/ultimas")
def ultimas():
    leituras = [dict(item) for item in listar_leituras(limite=10)]
    return jsonify(leituras)


def create_app() -> Flask:
    init_db()
    garantir_dados_exemplo()
    return app


app = create_app()


if __name__ == "__main__":
    port = int(os.getenv("FLASK_PORT", "5000"))
    app.run(debug=True, host="0.0.0.0", port=port)
