"""Ejemplo 14 - Registrar todas las peticiones en un fichero de log.

Es lo que hace nginx con su access.log, escrito a mano: asi se ve de donde sale cada campo.
"""
from datetime import datetime
from http.server import BaseHTTPRequestHandler, HTTPServer


class MiServidor(BaseHTTPRequestHandler):
    def do_GET(self):
        estado = 200 if self.path == "/" else 404
        datos = ("<h1>Inicio</h1>\n" if estado == 200 else "<h1>404</h1>\n").encode("utf-8")
        self.send_response(estado)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(datos)))
        self.end_headers()
        self.wfile.write(datos)

        momento = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
        linea = f'{self.client_address[0]} [{momento}] "{self.command} {self.path}" {estado} {len(datos)}'
        with open("acceso.log", "a", encoding="utf-8") as f:
            f.write(linea + "\n")
        print(linea)

    def log_message(self, formato, *args):
        pass                                # se apaga el log que trae Python: va el nuestro


HTTPServer.allow_reuse_address = False
print("Servidor escuchando en http://127.0.0.1:8000  (Ctrl+C para parar)")
try:
    HTTPServer(("127.0.0.1", 8000), MiServidor).serve_forever()
except KeyboardInterrupt:
    print("Servidor parado.")
