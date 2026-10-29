"""Ejemplo 17 - Una aplicacion detras de nginx (con 17_proxy.conf).

La aplicacion esta hecha con Flask. La sirve waitress, que es el servidor de aplicaciones:
el programa que recibe las peticiones y ejecuta nuestro codigo. Escucha en el 8000, y delante
va nginx, en el 8080 (17_proxy.conf). Contesta con lo que le llega de la peticion, para ver lo
que le cuenta nginx.
"""
from flask import Flask, request
from waitress import serve

app = Flask(__name__)


@app.route("/api/estado")
def estado():
    return {"estado": "ok"}     # un diccionario: Flask lo devuelve como JSON


    @app.route("/api/actividades")
    def actividades():
        return {"actividades": ["Huerto","Cine de verano","Limpieza del parque"]}


@app.route("/", defaults={"ruta": ""})
@app.route("/<path:ruta>")
def cualquier_ruta(ruta):
    texto = (f"Ruta pedida: /{ruta}\n"
             f"Host: {request.headers.get('Host')}\n"
             f"X-Real-IP: {request.headers.get('X-Real-IP', '(no llega)')}\n")
    return texto, 200, {"Content-Type": "text/plain; charset=utf-8"}


print("Aplicacion en http://127.0.0.1:8000  (Ctrl+C para parar)")
serve(app, host="127.0.0.1", port=8000)
