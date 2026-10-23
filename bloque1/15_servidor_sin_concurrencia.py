"""Ejemplo 15 - Un servidor que atiende de UNO EN UNO (el problema).

Cada peticion tarda 2 segundos a proposito. Con un solo hilo, la segunda peticion espera a
que acabe la primera. Se mide con cliente_prueba.py, en otra terminal.
"""
import time
from http.server import BaseHTTPRequestHandler, HTTPServer


class MiServidor(BaseHTTPRequestHandler):
    def do_GET(self):
        time.sleep(2)                       # como si consultara una base de datos lenta
        datos = b"listo"
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.send_header("Content-Length", str(len(datos)))
        self.end_headers()
        self.wfile.write(datos)

    def log_message(self, formato, *args):
        pass


HTTPServer.allow_reuse_address = False
print("SIN concurrencia en http://127.0.0.1:8000  (Ctrl+C para parar)")
try:
    HTTPServer(("127.0.0.1", 8000), MiServidor).serve_forever()
except KeyboardInterrupt:
    print("Servidor parado.")
