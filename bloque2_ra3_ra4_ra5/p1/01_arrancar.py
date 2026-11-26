"""Ejemplo 1 - El servidor de aplicaciones: carga la aplicacion que dice la configuracion.

Uso:  python 01_arrancar.py 01_biblioteca.toml
El .toml dice que aplicacion se carga, con que parametros la sirve waitress, que ajustes
lleva Flask y, si lo pide, a que fichero va el registro. Para cambiar algo se toca el .toml
y se reinicia: el codigo no se toca.
"""
import importlib
import logging
import socket
import sys
import tomllib

from waitress import serve

with open(sys.argv[1], "rb") as f:
    config = tomllib.load(f)

logging.basicConfig(**config.get("registro", {}))       # el log, si el .toml lo pide
app = importlib.import_module(config["aplicacion"]["modulo"]).app
app.config.update(config.get("flask", {}))              # los ajustes de Flask

# Si el puerto ya esta ocupado, que falle aqui: en Windows, waitress arrancaria igual
host, puerto = config["waitress"]["listen"].rsplit(":", 1)
with socket.socket() as prueba:
    prueba.bind((host, int(puerto)))

print(f"Cargada {config['aplicacion']['modulo']} con {sys.argv[1]}")
print(f"Aplicacion en http://{config['waitress']['listen']}  (Ctrl+C para parar)")
serve(app, **config["waitress"])
