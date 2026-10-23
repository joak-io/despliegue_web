"""Ejemplo 12 - Una API: el servidor devuelve JSON en vez de HTML.

Es lo que hay detras de una aplicacion de movil o de una web moderna.
"""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

ALUMNOS = [
    {"id": 1, "nombre": "Ana", "curso": "2DAW"},
    {"id": 2, "nombre": "Luis", "curso": "2DAW"},
    {"id": 3, "nombre": "Marta", "curso": "2DAW"},
]


class MiServidor(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/api/alumnos":
            self.enviar_json(200, ALUMNOS)
        elif self.path.startswith("/api/alumnos/"):
            numero = self.path.rsplit("/", 1)[-1]
            alumno = next((a for a in ALUMNOS if str(a["id"]) == numero), None)
            if alumno:
                self.enviar_json(200, alumno)
            else:
                self.enviar_json(404, {"error": "No existe ese alumno"})
        else:
            self.enviar_json(404, {"error": "Ruta desconocida"})

    def enviar_json(self, estado, objeto):
        datos = (json.dumps(objeto, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
        self.send_response(estado)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(datos)))
        self.end_headers()
        self.wfile.write(datos)


HTTPServer.allow_reuse_address = False
print("API en http://127.0.0.1:8000/api/alumnos  (Ctrl+C para parar)")
try:
    HTTPServer(("127.0.0.1", 8000), MiServidor).serve_forever()
except KeyboardInterrupt:
    print("Servidor parado.")
