import json
from pathlib import Path
from urllib.parse import urlparse
from wsgiref.simple_server import make_server

from cierre_de_caja import calcular_cierre
from surtidores import calcular_planilla


ROOT = Path(__file__).resolve().parent
MAX_REQUEST_SIZE = 1_000_000


def _json_response(start_response, status, data):
    body = json.dumps(data, ensure_ascii=False).encode("utf-8")
    start_response(
        status,
        [
            ("Content-Type", "application/json; charset=utf-8"),
            ("Content-Length", str(len(body))),
            ("Cache-Control", "no-store"),
        ],
    )
    return [body]


def app(environ, start_response):
    method = environ.get("REQUEST_METHOD", "GET").upper()
    route = urlparse(environ.get("PATH_INFO", "/")).path.rstrip("/") or "/"

    if method == "GET":
        pages = {
            "/": ROOT / "surtidores" / "code.html",
            "/surtidores": ROOT / "surtidores" / "code.html",
            "/cierre-de-caja": ROOT / "cierre_de_caja" / "code.html",
        }
        file_path = pages.get(route)
        if file_path is None:
            return _json_response(
                start_response, "404 Not Found", {"error": "Página no encontrada."}
            )

        try:
            body = file_path.read_bytes()
        except OSError:
            return _json_response(
                start_response, "404 Not Found",
                {"error": "No se encontró la página solicitada."},
            )

        start_response(
            "200 OK",
            [
                ("Content-Type", "text/html; charset=utf-8"),
                ("Content-Length", str(len(body))),
                ("Cache-Control", "no-cache"),
            ],
        )
        return [body]

    if method == "POST":
        endpoints = {
            "/api/surtidores/calcular": calcular_planilla,
            "/api/cierre-de-caja/calcular": calcular_cierre,
        }
        calculate = endpoints.get(route)
        if calculate is None:
            return _json_response(
                start_response, "404 Not Found", {"error": "Endpoint no encontrado."}
            )

        try:
            content_length = int(environ.get("CONTENT_LENGTH", "0"))
            if content_length <= 0 or content_length > MAX_REQUEST_SIZE:
                raise ValueError("El tamaño de la solicitud no es válido.")

            body = environ["wsgi.input"].read(content_length)
            payload = json.loads(body.decode("utf-8"))
            if not isinstance(payload, dict):
                raise ValueError("Se esperaba un objeto JSON.")

            result = calculate(payload)
            return _json_response(start_response, "200 OK", result)
        except (UnicodeDecodeError, json.JSONDecodeError, ValueError) as error:
            return _json_response(
                start_response, "400 Bad Request", {"error": str(error)}
            )

    return _json_response(
        start_response, "405 Method Not Allowed", {"error": "Método no permitido."}
    )


def main():
    server = make_server("127.0.0.1", 8000, app)
    print("Interfaz disponible en http://127.0.0.1:8000")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nCerrando servidor...")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
