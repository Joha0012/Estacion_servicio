from pathlib import Path

from flask import Flask, jsonify, request, send_file

from cierre_de_caja import calcular_cierre
from surtidores import calcular_planilla


ROOT = Path(__file__).resolve().parent
MAX_REQUEST_SIZE = 1_000_000

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = MAX_REQUEST_SIZE


@app.get("/")
@app.get("/surtidores")
def surtidores():
    return send_file(ROOT / "surtidores" / "code.html")


@app.get("/cierre-de-caja")
def cierre_de_caja():
    return send_file(ROOT / "cierre_de_caja" / "code.html")


def calcular_endpoint(calcular):
    if not request.is_json:
        return jsonify(error="Se esperaba una solicitud JSON."), 400

    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify(error="Se esperaba un objeto JSON."), 400

    try:
        return jsonify(calcular(payload))
    except ValueError as error:
        return jsonify(error=str(error)), 400


@app.post("/api/surtidores/calcular")
def api_surtidores():
    return calcular_endpoint(calcular_planilla)


@app.post("/api/cierre-de-caja/calcular")
def api_cierre_de_caja():
    return calcular_endpoint(calcular_cierre)


@app.errorhandler(413)
def solicitud_demasiado_grande(error):
    return jsonify(error="El tamaño de la solicitud no es válido."), 413


def main():
    app.run(host="127.0.0.1", port=8000, debug=False)


if __name__ == "__main__":
    main()
