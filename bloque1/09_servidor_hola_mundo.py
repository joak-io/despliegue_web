"""Ejemplo 9 - El servidor web mas pequeno posible.

Python trae un servidor HTTP de serie (modulo http.server): no hay que instalar nada.
Se arranca, se abre el navegador en http://127.0.0.1:8000 y ya hay un servidor web.
Para pararlo: Ctrl+C en su terminal.
"""
from http.server import BaseHTTPRequestHandler, HTTPServer


class MiServidor(BaseHTTPRequestHandler):
    def do_GET(self):
        datos = "<h1>Hola mundo</h1><p>Mi primer servidor web.</p>\n".encode("utf-8")
        self.send_response(200)                               # codigo de estado
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(datos)))
        self.end_headers()                                    # linea en blanco
        self.wfile.write(datos)                               # el cuerpo, en bytes


# En Windows, sin esto, un segundo servidor en el mismo puerto arrancaria sin avisar
HTTPServer.allow_reuse_address = False

print("Servidor escuchando en http://127.0.0.1:8000  (Ctrl+C para parar)")
try:
    HTTPServer(("127.0.0.1", 8000), MiServidor).serve_forever()
except KeyboardInterrupt:
    print("Servidor parado.")
