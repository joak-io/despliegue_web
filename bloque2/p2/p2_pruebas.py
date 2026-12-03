"""Ejemplo 2 - Probar lo desplegado: funcionamiento y rendimiento.

1. De funcionamiento: cada ruta, con el codigo que tiene que devolver.
2. De rendimiento (carga): 40 busquedas, 8 a la vez, cronometradas. Cada busqueda tarda
   0,1 s en la aplicacion, como si consultara una base de datos.
Se lanza con la biblioteca arrancada, y se repite despues de cada cambio.
Uso:  python 02_pruebas.py          (contra la aplicacion, http://127.0.0.1:8000)
"""
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

BASE = "http://127.0.0.1:8000"       # 127.0.0.1 y no localhost, que en Windows es mas lento
PRUEBAS = [                          # ruta, codigo que tiene que devolver
    ("/", 200),
    ("/static/estilo.css", 200),
    ("/api/libros/1", 200),
    ("/api/libros/99", 404),
    ("/prestamos", 401),
    ("/no-existe", 404),
    ("/api/media/2", 500),
    ("/api/buscar?q=nada", 200),
]
PETICIONES = 40
A_LA_VEZ = 8


def codigo_de(ruta):
    try:
        return urllib.request.urlopen(BASE + ruta).status
    except urllib.error.HTTPError as error:      # 4xx y 5xx llegan como excepcion
        return error.code


def pedir(_numero):
    inicio = time.time()
    urllib.request.urlopen(BASE + "/api/buscar?q=niebla").read()
    return time.time() - inicio


print("Prueba de funcionamiento de Joaquin:")
bien = 0
for ruta, esperado in PRUEBAS:
    codigo = codigo_de(ruta)
    bien += codigo == esperado
    print(f"  {'OK   ' if codigo == esperado else 'FALLO'} {ruta} -> {codigo}")
print(f"  {bien} de {len(PRUEBAS)} pruebas bien")

print("Prueba de carga:")
inicio = time.time()
with ThreadPoolExecutor(max_workers=A_LA_VEZ) as grupo:
    tiempos = list(grupo.map(pedir, range(PETICIONES)))
total = time.time() - inicio
print(f"  {PETICIONES} peticiones, {A_LA_VEZ} a la vez: {total:.2f} s en total")
print(f"  {PETICIONES / total:.1f} peticiones por segundo")
print(f"  espera media {sum(tiempos) / PETICIONES:.2f} s, la peor {max(tiempos):.2f} s")
