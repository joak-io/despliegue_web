"""Ejemplo 16 - El mismo servidor, atendiendo a VARIOS A LA VEZ.

Unica diferencia con el 15: ThreadingHTTPServer en vez de HTTPServer. Cada peticion se
atiende en su propio hilo.
"""
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class MiServidor(BaseHTTPRequestHandler):
    def do_GET(self):
        time.sleep(2)                       # exactamente lo mismo que en el 15
        datos = b"listo"
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.send_header("Content-Length", str(len(datos)))
        self.end_headers()
        self.wfile.write(datos)

    def log_message(self, formato, *args):
        pass


ThreadingHTTPServer.allow_reuse_address = False
print("CON concurrencia en http://127.0.0.1:8000  (Ctrl+C para parar)")
try:
    ThreadingHTTPServer(("127.0.0.1", 8000), MiServidor).serve_forever()
except KeyboardInterrupt:
    print("Servidor parado.")
