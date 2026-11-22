# Guía de estudio: Joaquín, bloque C (scripts, pruebas, nube y manual)

Resumen para preparar la presentación del **servidor web del Festival de Cine de Verano**. Solo trae tu parte. Al final están lo que hacen Rubén y Daniel, para ver dónde encaja lo tuyo, y un bloque para pegar en Claude.

Para verlo bien en VS Code: Ctrl + Shift + V.

---

## 1. Qué te toca

| Pasos | Qué es |
|---|---|
| 1 y 2 | Preparar el entorno: la carpeta `C:\daw\trabajo1`, el repositorio de GitHub y el `.gitignore` |
| 11 | `arrancar.sh` y `parar.sh` |
| 12 | `pruebas.sh`: una prueba por cada cosa que pide el cliente |
| 13 | El análisis del log, con `analizar.py` ampliado |
| 14 | El contenedor Docker con la web pública, probado en GitHub Codespaces |
| — | **Juntar el manual** |

**Del manual explicas:** la estructura (sección 1), el arranque y la parada (2), los logs (5), las pruebas (7), restaurar la configuración (8), la arquitectura (9) y las decisiones (10).

---

## 2. Tus archivos

**Usas `arrancar.sh`, `parar.sh`, `pruebas.sh`, `pruebas.txt`, `logs/analizar.py`, `logs/analisis.txt`, `contenedor/Dockerfile`, `contenedor/default.conf`, `contenedor/sitio/`, `contenedor/contenedor.txt`, `.gitignore`, `.gitattributes` y `manual.md`.**

| Archivo | Para qué |
|---|---|
| `arrancar.sh` | Para lo que haya, copia la configuración a nginx, arranca nginx, la API y los avisos, y pasa las pruebas |
| `parar.sh` | Para solo nuestros procesos, por su número de proceso (PID) |
| `pruebas.sh` | Las pruebas automáticas |
| `pruebas.txt` | El resultado de la última vez que se pasaron |
| `logs/analizar.py` | El analizador del ejemplo 8, ampliado |
| `logs/analisis.txt` | Su resultado |
| `contenedor/Dockerfile` | Cómo se construye la imagen |
| `contenedor/default.conf` | La configuración de nginx dentro del contenedor |
| `contenedor/sitio/` | Copia de las páginas de Rubén |
| `contenedor/contenedor.txt` | La prueba de que funcionó en Codespaces |
| `.gitignore` / `.gitattributes` | Qué no se sube (la `.key`, los `pid.txt`, los logs) y los saltos de línea en formato LF |
| `manual.md` | El manual completo |

---

## 3. `arrancar.sh` y `parar.sh` (paso 11)

```bash
#!/bin/bash
bash parar.sh                                   # 1. para lo que hubiera
cp -r nginx/conf nginx/sitios /c/daw/nginx/     # 2. copia la configuración y las páginas
cd /c/daw/nginx
./nginx -t || exit 1                            # 3. si la configuración está mal, para aquí
./nginx &                                       # 4. nginx, de fondo
cd - > /dev/null
python api/app.py > logs/api_salida.txt 2>&1 &  # 5. la API (de Daniel), de fondo
echo $! > api/pid.txt                           #    y guarda su PID
python avisos/avisos.py > logs/avisos_salida.txt 2>&1 &
echo $! > avisos/pid.txt
sleep 3                                         # 6. espera a que arranquen
bash pruebas.sh | tee pruebas.txt               # 7. pruebas: en pantalla y en el fichero
```

| Trozo | Qué significa |
|---|---|
| `&` al final | El programa se queda funcionando de fondo y el script sigue |
| `$!` | El PID del último programa lanzado de fondo |
| `\|\| exit 1` | "Si lo anterior falla, sal". Así nunca se arranca con una configuración rota |
| `> fichero 2>&1` | La salida normal (1) y los errores (2) van al mismo fichero |
| `cd -` | Vuelve a la carpeta anterior. `> /dev/null` es para que no la escriba en pantalla |
| `tee` | Escribe a la vez en pantalla y en un fichero |
| `sleep 3` | Si no se espera, las pruebas empiezan antes de que la API escuche y fallan |

```bash
#!/bin/bash
kill $(cat api/pid.txt avisos/pid.txt 2> /dev/null) 2> /dev/null
rm -f api/pid.txt avisos/pid.txt
(cd /c/daw/nginx && ./nginx -s stop 2> /dev/null)
sleep 1
```

- `kill` con los PID guardados para **solo** nuestros dos Python. **Nunca** `taskkill //IM python.exe`, que pararía todos los Python del equipo.
- `2> /dev/null` esconde los errores, por ejemplo si no había nada arrancado.
- Los `( ... )` hacen el `cd` en una subshell, así el script no cambia de carpeta.
- `arrancar.sh` llama primero a `parar.sh`, así que se puede ejecutar dos veces sin que choquen los puertos.

---

## 4. `pruebas.sh` (paso 12)

Hay cuatro funciones de ayuda y después una línea por prueba:

```bash
P=https://publica.localhost:8443
D=http://descargas.localhost:8080

# solo el código de la respuesta (-k: el certificado es nuestro)
codigo()   { curl -sk -o /dev/null -w "%{http_code}" "$@"; }
# compara lo que sale con lo que tiene que salir
prueba()   { [ "$2" = "$3" ] && echo "OK    $1" || echo "FALLO $1: $2 (tenia que ser $3)"; }
# que la respuesta traiga una cabecera
cabecera() { curl -skI "${@:3}" | grep -qi "$2" && echo "OK    $1" || echo "FALLO $1"; }
# que la página diga un texto
texto()    { curl -sk "${@:3}" | grep -q "$2" && echo "OK    $1" || echo "FALLO $1"; }
```

| Trozo | Qué significa |
|---|---|
| `-s` | Silencioso, sin barra de progreso |
| `-k` | Acepta el certificado autofirmado |
| `-o /dev/null` | Tira el cuerpo de la respuesta |
| `-w "%{http_code}"` | Escribe solo el código (200, 404...) |
| `-I` | Pide solo las cabeceras (petición HEAD) |
| `"$@"` | Todos los argumentos que recibe la función |
| `"${@:3}"` | Los argumentos desde el tercero (la URL y las opciones de curl) |
| `grep -q` / `-qi` | Solo dice si lo encuentra o no. `-i` no distingue mayúsculas |

Ejemplos:

```bash
prueba "abonados, con usuario" "$(codigo -u lucia:palomitas $P/socios/)" 200
cabecera "gzip" "Content-Encoding: gzip" -H "Accept-Encoding: gzip" $P/

# Server sin versión: el "!" da la vuelta al grep (OK si NO encuentra "nginx/")
! curl -skI $P/ | grep -q "Server: nginx/" && echo "OK    Server sin version" || echo "FALLO ..."

# El 413: un cuerpo de 2000 bytes, cuando el límite de la API es 1 KB
head -c 2000 /dev/zero | tr '\0' a > grande.txt
prueba "API, mas de 1 KB: 413" "$(codigo --data-binary @grande.txt $P/api/peliculas)" 413
rm -f grande.txt
```

- En el `pruebas.txt` actual salen **28 OK**, en 6 grupos: web pública, cabeceras, zonas, descargas, API y avisos por la web.
- ⚠️ **Ojo:** la tabla de la sección 7 del manual tiene **32** pruebas. Las tres del 8001 directo (`/avisos` 200, POST 201 y `/otra` 404) y "avisos web, uno nuevo" (POST 201) **no están en `pruebas.sh`**. La variable `A=http://127.0.0.1:8001` está definida, pero no se usa. Si el profe compara las dos cosas, verá la diferencia: añadid esas pruebas o quitadlas de la tabla.
- **El 502 se prueba a mano**, porque hay que parar la API: `kill $(cat api/pid.txt)` y después curl a `/api/peliculas`. Sale el `50x.html` de Rubén.

---

## 5. El análisis del log (paso 13)

```bash
python logs/analizar.py /c/daw/trabajo1/logs/publica.log > logs/analisis.txt
```

Cada línea del log (formato `detallado`, de Rubén) tiene este aspecto:
`2026-11-16T15:20:40+01:00 | 127.0.0.1 | GET /api/peliculas/2 | 200 | 43 bytes | 0.003 s`

```python
for linea in f:
    momento, ip, metodo_ruta, estado, enviados, tardo = linea.split(" | ")
    ruta = metodo_ruta.split(" ")[1]                 # "GET /ruta" -> "/ruta"
    peticiones.append((ruta, estado))
    tiempos.append((float(tardo.split()[0]), ruta))  # "0.003 s" -> 0.003

# Lo que añadiste al ejemplo 8:
print(f"Tiempo Medio: {sum(t for t, r in tiempos) / len(tiempos):.3f} s")
lenta, ruta = max(tiempos)          # max de tuplas: compara primero el tiempo
print(f"La mas lenta: {ruta} ({lenta:.3f} s)")
errores = [e for r, e in peticiones if int(e) >= 400]
print(f"Errores (400 o más): {100 * len(errores)/len(peticiones):.1f} %")
```

- `split(" | ")` separa cada línea en sus 6 campos.
- `Counter(...).most_common()` cuenta cuántas veces sale cada código o ruta y los ordena.
- `max(tiempos)` funciona porque cada tupla es `(tiempo, ruta)`: compara primero por el tiempo.

**El resultado** (`logs/analisis.txt`): 24 peticiones, tiempo medio de 0.001 s, la más lenta `/avisos` (0.015 s) y un 33.3 % de errores.

- La más lenta es `/avisos` porque nginx tiene que esperar a otro programa: el servicio de avisos de Daniel. ⚠️ El manual dice "es de la API", pero `/avisos` es el **servicio de avisos** (8001), no la API (8000).
- El 33.3 % de errores lo provocan **las pruebas a propósito**: 401, 403, 404 y 413. No son fallos de verdad.
- Los logs están en `C:\daw\trabajo1\logs\` porque el `nginx.conf` dice `../trabajo1/logs/...`. ⚠️ La tabla de logs del manual dice `C:\daw\nginx\logs\`; lo correcto es `trabajo1\logs`.
- En `analisis.txt` sale `m�s` en vez de "más": es un problema de codificación de Windows. Por eso el resto va sin tildes.

---

## 6. El contenedor (paso 14)

```dockerfile
FROM nginx:alpine                                  # imagen oficial de nginx, sobre Alpine Linux (muy ligera)
COPY default.conf /etc/nginx/conf.d/default.conf   # nuestra configuración
COPY sitio/ /usr/share/nginx/html/                 # nuestras páginas
```

```nginx
server_tokens off;
log_format detallado '... | $request_time s';      # el mismo formato que el servidor principal

server {
    listen        80;
    root          /usr/share/nginx/html;
    index         index.html;
    access_log    /var/log/nginx/access.log detallado;
    error_page    404             /404.html;
    error_page    500 502 503 504 /50x.html;
}
```

```bash
cd contenedor
docker build -t mi-web .                          # construye la imagen y la llama mi-web
docker run -d -p 8080:80 --name web mi-web        # -d: de fondo; -p: el 8080 de fuera va al 80 de dentro
curl -I http://localhost:8080/                    # 200 y "Server: nginx" sin versión
curl http://localhost:8080/noexiste               # nuestra 404
docker logs web                                   # el log, en formato detallado
docker stop web && docker rm web
```

- **Imagen** = la plantilla. **Contenedor** = una imagen funcionando.
- **El problema que tuviste:** el contenedor se caía al arrancar. `default.conf` llevaba un bloque `http {}` y el `log_format` estaba dentro del `server`. Los ficheros de `conf.d/` ya se cargan **dentro** del `http` del nginx de la imagen, así que no puede haber otro `http`. Y `log_format` solo vale a nivel `http`, por eso va arriba del todo.
- **En `contenedor.txt`**: `docker ps` con el contenedor corriendo, el `200` con `Server: nginx` sin versión y las líneas del log. Los `/socios/` dan 404 porque el contenedor **solo lleva la web pública**: los abonados, la API y los avisos siguen en el servidor principal.
- **Codespaces** = una máquina Linux en la nube de GitHub, con Docker ya instalado. Sirve para demostrar que el contenedor se levanta igual en cualquier sitio.

---

## 7. Restaurar la configuración y git

```bash
git checkout nginx/conf/nginx.conf      # vuelve a la última versión guardada en git
git checkout .                          # lo mismo, para todo
bash arrancar.sh
```

- **`.gitignore`**: no sube la `.key` (es secreta), los `pid.txt` (cambian en cada arranque) ni los logs.
- **`.gitattributes` con `eol=lf`**: arregló los 401 de los abonados. Windows guardaba `usuarios.txt` con CRLF y nginx leía la contraseña con un `\r` al final.
- **`git push` sin rama remota**: la rama local era `master` y en GitHub `main`. Se arregló con `git branch -M main` y `git push -u origin main`.

---

## 8. La arquitectura (sección 9 del manual)

```text
cliente ──HTTP 8080 / HTTPS 8443──► nginx ──/api/───► API Flask+waitress (127.0.0.1:8000)
                                         └─/avisos─► servicio de avisos  (127.0.0.1:8001)
```

- **Capa de entrada**: nginx, de Rubén. Es lo único que da la cara.
- **Capa de aplicación**: la API y los avisos, de Daniel. Solo escuchan en `127.0.0.1`.
- **En varias máquinas o en la nube**: nginx con IP pública y un certificado de Let's Encrypt; la API y los avisos en otras máquinas (su IP en el `upstream`); un firewall que solo abra el 80 y el 443; varias copias de la API en el `upstream` para repartir la carga; y cada pieza en su contenedor (el tuyo es el primero).

---

## 9. Lo que hacen los demás y dónde se junta con lo tuyo

**Rubén, bloque A (nginx y la web)**

- El `nginx.conf` completo: sitios por nombre, 444, HTTPS con certificado autofirmado, redirección 301, cabeceras de seguridad, zonas (`/socios/`, `/admin/`, `/oficina/`) y descargas.
- **Dónde se junta contigo:** tu `arrancar.sh` copia su `nginx/conf` y sus `nginx/sitios`. Tus pruebas comprueban sus códigos (301, 401, 403, 444...). Tu `analizar.py` lee el log con su formato `detallado`. Tu contenedor usa sus páginas.
- ⚠️ La línea de su redirección es `return 301 https://host:8443request_uri;` (le faltan los `$`). Tu prueba sale OK porque solo mira el 301, no la dirección. Podrías añadir una prueba con `curl -sI ... | grep Location`.

**Daniel, bloque B (los programas en Python)**

- **La API** (`api/app.py`): Flask con waitress (4 hilos) en el 8000. Responde a `/api/peliculas`, `/api/peliculas/<n>`, `/api/quien` (devuelve la `X-Real-IP`) y `/api/lenta` (tarda 2 s).
- **Los avisos** (`avisos/avisos.py`): un servicio en el 8001, con GET y POST. Se guardan en memoria.
- **La concurrencia** (`api/cliente.py`): 4 peticiones a la vez tardan unos 2 s y 8 tardan unos 4 s, porque solo hay 4 hilos.
- **Dónde se junta contigo:** tu `arrancar.sh` lanza sus dos programas y guarda sus PID, y `parar.sh` los para. Tus pruebas de la API (200, 404, X-Real-IP, 413) y de los avisos (401, 200) comprueban lo suyo. Su ruta `/avisos` es la más lenta de tu análisis.

---

## 10. Preguntas que te pueden hacer

1. ¿Por qué guardas el PID y no usas `taskkill`? → Para parar solo nuestros procesos.
2. ¿Qué pasa si quitas el `sleep 3`? → Las pruebas empiezan antes de que la API escuche y fallan con 502.
3. ¿Qué hace `|| exit 1`? → Si `nginx -t` falla, el script se para y no arranca nada roto.
4. ¿Cómo sabe `codigo()` el código HTTP? → Con `-w "%{http_code}"`, tirando el cuerpo con `-o /dev/null`.
5. ¿Por qué el 33 % de errores no es preocupante? → Los provocan las pruebas a propósito.
6. ¿Qué diferencia hay entre imagen y contenedor? ¿Qué hace `-p 8080:80`?
7. ¿Por qué el `default.conf` no lleva `http {}`?
8. ¿Qué es `.gitignore` y por qué está la `.key` en él?
9. ¿Cómo pasarías esto a la nube? → Mira la sección 8.

---

## 11. Contexto para pegar en Claude

Copia este bloque, pégalo en Claude y adjunta este archivo, `arrancar.sh`, `pruebas.sh`, `analizar.py`, el `Dockerfile` y `default.conf`.

```text
Soy Joaquín, estudiante de 2º de DAW, asignatura Despliegue de Aplicaciones
Web. Con dos compañeros (Rubén y Daniel) hemos montado en Windows, con nginx y
Git Bash, el servidor web de un cliente ficticio: el "Festival de Cine de
Verano". Lo tengo que presentar y defender ante el profesor.

Mi parte (bloque C):
- El entorno: carpeta, repositorio privado de GitHub, .gitignore y
  .gitattributes (eol=lf).
- arrancar.sh y parar.sh en bash: copian la configuración a nginx, ejecutan
  nginx -t, lanzan nginx y dos programas Python de fondo con &, guardan su PID
  con $! y los paran con kill.
- pruebas.sh: pruebas automáticas con curl (-sk, -o /dev/null,
  -w "%{http_code}", -I) y grep, con funciones codigo/prueba/cabecera/texto.
- Análisis del log de nginx con un script Python (split, Counter, max):
  tiempo medio, la petición más lenta y el % de errores.
- Un contenedor Docker (FROM nginx:alpine + default.conf + páginas), probado
  en GitHub Codespaces.
- Juntar el manual del servidor.
Rubén hizo el nginx.conf y las páginas; Daniel, la API en Flask+waitress
(puerto 8000) y un servicio de avisos (8001), los dos detrás de nginx.

Te adjunto mi guía de estudio y mis scripts. Quiero que:
1. Me amplíes la explicación de cada línea de bash, Python y Docker.
2. Me expliques los conceptos que hay detrás (procesos y PID, redirecciones
   en bash, códigos HTTP, logs, imágenes y contenedores, git).
3. Me hagas preguntas de examen de una en una, como si fueras el profesor,
   y me corrijas.
Explícalo en español y sin dar nada por sabido.
```
