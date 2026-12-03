"""Ejemplo 1 - Anade un socio al fichero de socios, con el resumen (hash) de su contrasena.

Uso:  python 01_crear_socio.py socios.txt ana socio 1234
          (fichero, usuario, rol y contrasena). La contrasena no se guarda: solo su resumen.
"""
import sys

from werkzeug.security import generate_password_hash

fichero, usuario, rol, contrasena = sys.argv[1:5]
with open(fichero, "a", encoding="utf-8") as f:
    f.write(f"{usuario}:{rol}:{generate_password_hash(contrasena)}\n")
print(f"Socio {usuario} ({rol}) anadido a {fichero}")
