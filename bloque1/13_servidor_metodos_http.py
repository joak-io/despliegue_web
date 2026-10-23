"""Ejemplo 13 - GET y POST no son lo mismo.

GET  -> pedir. Los datos van en la URL: se ven.
POST -> enviar. Los datos van en el cuerpo: la URL sigue limpia.
"""
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

FORMULARIO = """
<h1>Prueba de GET y POST</h1>
<form method="GET" action="/enviar">
  <input name="nombre" placeholder="tu nombre"> <button>Enviar con GET</button>
</form>
<form method="POST" action="/enviar">
  <input name="nombre" placeholder="tu nombre"> <button>Enviar con POST</button>
</form>
"""


class MiServidor(BaseHTTPRequestHandler):
    def do_GET(self):
        trozos = urlparse(self.path)
        if trozos.path == "/enviar":
            datos = parse_qs(trozos.query)
            self.responder(f"<h1>Llego por GET</h1><p>Datos: {datos}</p>")
        else:
            self.responder(FORMULARIO)

    def do_POST(self):
        longitud = int(self.headers.get("Content-Length", 0))
        datos = parse_qs(self.rfile.read(longitud).decode("utf-8"))
        self.responder(f"<h1>Llego por POST</h1><p>Datos: {datos}</p>")

    def responder(self, html):
        datos = (html + "\n").encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(datos)))
        self.end_headers()
        self.wfile.write(datos)


HTTPServer.allow_reuse_address = False
print("Servidor escuchando en http://127.0.0.1:8000  (Ctrl+C para parar)")
try:
    HTTPServer(("127.0.0.1", 8000), MiServidor).serve_forever()
except KeyboardInterrupt:
    print("Servidor parado.")
