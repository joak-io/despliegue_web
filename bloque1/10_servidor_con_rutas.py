"""Ejemplo 10 - Varias rutas: el servidor responde distinto segun la URL.

Lo que no esta en la lista tiene que dar 404, no un 200 con una pagina de error.
"""
from http.server import BaseHTTPRequestHandler, HTTPServer

PAGINAS = {
    "/": "<h1>Inicio</h1><p><a href='/contacto'>Ir a contacto</a></p>",
    "/contacto": "<h1>Contacto</h1><p>correo@ejemplo.es</p>",
    "/sobre-mi": "<h1>Sobre mi</h1><p>Alumnado de 2 DAW.</p>",
}


class MiServidor(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path in PAGINAS:
            estado, cuerpo = 200, PAGINAS[self.path]
        else:
            estado, cuerpo = 404, "<h1>404</h1><p>Esa pagina no existe.</p>"
        datos = (cuerpo + "\n").encode("utf-8")
        self.send_response(estado)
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
