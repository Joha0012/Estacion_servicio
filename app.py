import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from cierre_de_caja import calcular_cierre
from surtidores import calcular_planilla


ROOT = Path(__file__).resolve().parent
MAX_REQUEST_SIZE = 1_000_000


class GasStationHandler(BaseHTTPRequestHandler):
    def _send_json(self, status, data):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _send_html(self, file_path):
        try:
            body = file_path.read_bytes()
        except OSError:
            self.send_error(404, "No se encontró la página solicitada.")
            return
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        route = urlparse(self.path).path.rstrip("/") or "/"
        pages = {
            "/": ROOT / "surtidores" / "code.html",
            "/surtidores": ROOT / "surtidores" / "code.html",
            "/cierre-de-caja": ROOT / "cierre_de_caja" / "code.html",
        }
        file_path = pages.get(route)
        if file_path is None:
            self.send_error(404, "Página no encontrada.")
            return
        self._send_html(file_path)

    def do_POST(self):
        route = urlparse(self.path).path
        endpoints = {
            "/api/surtidores/calcular": calcular_planilla,
            "/api/cierre-de-caja/calcular": calcular_cierre,
        }
        calculate = endpoints.get(route)
        if calculate is None:
            self._send_json(404, {"error": "Endpoint no encontrado."})
            return

        try:
            content_length = int(self.headers.get("Content-Length", "0"))
            if content_length <= 0 or content_length > MAX_REQUEST_SIZE:
                raise ValueError("El tamaño de la solicitud no es válido.")
            payload = json.loads(self.rfile.read(content_length).decode("utf-8"))
            if not isinstance(payload, dict):
                raise ValueError("Se esperaba un objeto JSON.")
            result = calculate(payload)
        except (UnicodeDecodeError, json.JSONDecodeError, ValueError) as error:
            self._send_json(400, {"error": str(error)})
            return

        self._send_json(200, result)

    def log_message(self, format_string, *args):
        print("%s - %s" % (self.address_string(), format_string % args))


def main():
    host = "127.0.0.1"
    port = 8000
    server = ThreadingHTTPServer((host, port), GasStationHandler)
    print("Interfaz disponible en http://%s:%s" % (host, port))
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nCerrando servidor...")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
