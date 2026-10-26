"""Ejemplo 11 - Servir ficheros de verdad desde el disco.

Un servidor web, en el fondo, busca un fichero en una carpeta y lo devuelve. Este ejemplo
crea una carpeta "www" con una pagina y un CSS, y la sirve.

Ojo a la comprobacion de seguridad: sin ella, cualquiera podria pedir
/../../windows/system32/algo y sacarnos ficheros del ordenador.
"""
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

RAIZ = Path("www").resolve()
TIPOS = {".html": "text/html; charset=utf-8", ".css": "text/css; charset=utf-8", ".png": "image/png"}

RAIZ.mkdir(exist_ok=True)
(RAIZ / "index.html").write_text(
    "<link rel='stylesheet' href='/estilo.css'>"
    "<h1>Pagina servida desde disco</h1><p>Este fichero esta en la carpeta www.</p>",
    encoding="utf-8")
(RAIZ / "estilo.css").write_text("body { font-family: sans-serif; background: #ddd; }",
                                 encoding="utf-8")


class MiServidor(BaseHTTPRequestHandler):
    def do_GET(self):
        fichero = (RAIZ / (self.path.lstrip("/") or "index.html")).resolve()
        if RAIZ not in fichero.parents:                  # SEGURIDAD: fuera de www, no
            self.enviar(403, b"Prohibido\n", "text/plain")
        elif not fichero.is_file():
            self.enviar(404, b"No encontrado\n", "text/plain")
        else:
            tipo = TIPOS.get(fichero.suffix, "application/octet-stream")
            self.enviar(200, fichero.read_bytes(), tipo)

    def enviar(self, estado, datos, tipo):
        self.send_response(estado)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(datos)))
        self.end_headers()
        self.wfile.write(datos)


HTTPServer.allow_reuse_address = False
print("Sirviendo la carpeta www en http://127.0.0.1:8000  (Ctrl+C para parar)")
try:
    HTTPServer(("127.0.0.1", 8000), MiServidor).serve_forever()
except KeyboardInterrupt:
    print("Servidor parado.")
