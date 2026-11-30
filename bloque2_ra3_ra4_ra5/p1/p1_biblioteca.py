"""Ejemplo 1 - La aplicacion de la biblioteca: vistas, plantilla, estaticos, una API y socios.

No se arranca sola: la sirve waitress con 01_arrancar.py y su configuracion:
    python 01_arrancar.py 01_biblioteca.toml
La plantilla esta en templates/libros.html y el CSS en static/estilo.css: Flask los busca ahi.
Los socios estan en el fichero que diga la configuracion (SOCIOS), con el resumen (hash) de
su contrasena, y se anaden con 01_crear_socio.py. La sesion va en una cookie firmada con
SECRET_KEY, que llega de una variable de entorno: nunca va en el codigo.
"""
import os
import time

from flask import Flask, abort, jsonify, render_template, request, session
from werkzeug.security import check_password_hash

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ["SECRET_KEY"]      # sin ella, no arranca

# ==== Lo del ejemplo 1: los libros, las vistas y los socios ====
LIBROS = [
    {"id": 1, "titulo": "El Quijote", "autor": "Cervantes"},
    {"id": 2, "titulo": "Niebla", "autor": "Unamuno"},
    {"id": 3, "titulo": "Nada", "autor": "Carmen Laforet"},
    {"id": 4, "titulo": "La Regenta", "autor": "Clarin"},
]


# ---- Las vistas: una funcion por ruta ----
@app.get("/")
def portada():
    return render_template("libros.html", libros=LIBROS)

@app.get("/api/libros")
def todos(): #PAso 12 aca me quede
    return jsonify(LIBROS)



@app.get("/api/libros/<int:numero>")
def un_libro(numero):
    for libro in LIBROS:
        if libro["id"] == numero:
            return jsonify(libro)
    return jsonify(error="No existe ese libro"), 404


# ---- Los socios y la sesion ----
def socios():
    """usuario -> (rol, resumen de la contrasena), del fichero que dice SOCIOS."""
    salida = {}
    if os.path.exists(app.config["SOCIOS"]):
        with open(app.config["SOCIOS"], encoding="utf-8") as f:
            for linea in f:
                if linea.strip():
                    usuario, rol, resumen = linea.strip().split(":", 2)
                    salida[usuario] = (rol, resumen)
    return salida


@app.post("/entrar")
def entrar():
    usuario = request.form.get("usuario", "")
    contrasena = request.form.get("contrasena", "")
    rol, resumen = socios().get(usuario, ("", ""))
    if not resumen or not check_password_hash(resumen, contrasena):
        return "Usuario o contrasena incorrectos\n", 401
    session.permanent = True                 # caduca cuando diga la configuracion
    session["usuario"] = usuario
    session["rol"] = rol
    return f"Hola, {usuario}\n"


@app.get("/prestamos")
def prestamos():
    if "usuario" not in session:
        abort(401)                           # no ha entrado: sin autenticar
    return f"Prestamos de {session['usuario']}: Niebla\n"



@app.get("/gestion")
def gestion():
    if "usuario" not in session:
        abort(401)
    if session["rol"] != "bibliotecario":
        abort(403)                           # ha entrado, pero no le toca
    return "Zona de gestion de la biblioteca\n"


# Solo el personal: si no hay usuario en la sesion es 401 (no ha entrado) y si su rol no es
# bibliotecario es 403 (ha entrado pero no le toca). sorted() sobre el diccionario de socios() da sus claves ordenadas.
@app.get("/api/socios")
def lista_socios():
    if "usuario" not in session:
        abort(401)
    if session["rol"] != "bibliotecario":
        abort(403)
    return jsonify(sorted(socios()))



@app.get("/salir")
def salir():
    session.clear()                          # se acabo la sesion
    return "Hasta pronto\n"


# ==== De otro dia: en el ejemplo 1 no hace falta leerlo ====
# /api/buscar y /api/media son de la practica 1 (la media falla a proposito: alli se arregla).
# /api/conexion es del ejemplo 2: lo que la aplicacion sabe de quien le pide, detras de nginx.
VALORACIONES = {1: [5, 4, 5], 2: [], 4:[3,4]}         # el libro 2 aun no tiene ninguna


@app.get("/api/buscar")
def buscar():
    time.sleep(0.1)                          # como si consultara una base de datos
    texto = request.args.get("q", "").lower()
    return jsonify([l for l in LIBROS if texto in l["titulo"].lower() or texto in l["autor"].lower()])


@app.get("/api/media/<int:numero>")
def media(numero):
    estrellas = VALORACIONES.get(numero, [])


    if not estrellas:
        return jsonify(error="Ese libro no tiene valoraciones"), 404


    return jsonify(media=round(sum(estrellas) / len(estrellas), 1))


@app.get("/api/conexion")
def conexion():
    # Lo que la aplicacion sabe de quien le pide: sirve para verlo detras de nginx (ejemplo 2)
    return jsonify(cliente=request.remote_addr, esquema=request.scheme)
