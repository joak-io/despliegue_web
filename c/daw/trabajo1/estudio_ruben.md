# Guía de estudio: Rubén, bloque A (nginx y la web)

Resumen para preparar la presentación del **servidor web del Festival de Cine de Verano**. Solo trae tu parte. Al final están lo que hacen Daniel y Joaquín, para ver dónde encaja lo tuyo, y un bloque para pegar en Claude.

Para verlo bien en VS Code: Ctrl + Shift + V.

---

## 1. Qué te toca

| Pasos | Qué es |
|---|---|
| 3 | Las páginas de la web pública y el `estilo.css` |
| 4 | El `nginx.conf` común: varios sitios en el mismo puerto y el `server` por defecto con **444** |
| 5 | El certificado y HTTPS (8443), la redirección **301** desde el 8080 y las cabeceras de seguridad |
| 6 | Las zonas: `/socios/` (usuario y contraseña), `/admin/` (solo este equipo) y `/oficina/` (solo una red) |
| 7 | Las descargas: `descargas.localhost` con listado de carpeta |
| — | **Juntar el `nginx.conf`**: metes los bloques de Daniel (`/api/` y `/avisos`) en el fichero final |

**Del manual explicas:** el mapa (sección 3), el certificado (sección 4), añadir un abonado y renovar el certificado (sección 8).

---

## 2. Tus archivos

**Usas `nginx.conf`, `usuarios.txt`, `publica.crt`, `index.html`, `programacion.html`, `sedes.html`, `404.html`, `50x.html`, `socios/index.html`, `estilo.css` y los tres carteles `.txt`.**

| Archivo | Para qué |
|---|---|
| `nginx/conf/nginx.conf` | Toda la configuración de nginx (los bloques `/api/` y `/avisos` son de Daniel) |
| `nginx/conf/usuarios.txt` | Los abonados con la contraseña cifrada (`apr1`) |
| `nginx/conf/publica.crt` | El certificado público. La `.key` **no** se entrega: está en el `.gitignore` |
| `nginx/sitios/publica/index.html` | Portada |
| `nginx/sitios/publica/programacion.html` | Qué película se pone cada noche |
| `nginx/sitios/publica/sedes.html` | Dónde se proyecta |
| `nginx/sitios/publica/404.html` | "Esa pelicula no esta en la cartelera" |
| `nginx/sitios/publica/50x.html` | "Se ha apagado el proyector" |
| `nginx/sitios/publica/socios/index.html` | La página de abonados, protegida |
| `nginx/sitios/publica/estilo.css` | Los estilos, compartidos por todas las páginas |
| `nginx/sitios/descargas/cartel_*.txt` | Los tres carteles (Cinema Paradiso, Kikujiro, Goonies) |

Todo se escribe en `trabajo1` y `arrancar.sh` (de Joaquín) lo copia a `C:\daw\nginx`.

---

## 3. El `nginx.conf`, por partes

### 3.1 Lo común (dentro de `http`)

```nginx
server_tokens off;                  # la cabecera Server sale como "nginx", sin versión
client_max_body_size 1m;

gzip              on;               # comprime las respuestas
gzip_min_length   256;              # las de menos de 256 bytes no se comprimen
gzip_types        text/plain text/css application/javascript application/json;

log_format detallado '$time_iso8601 | $remote_addr | $request_method $request_uri | $status | $body_bytes_sent bytes | $request_time s';
```

- **`server_tokens off`**: no se dice qué versión de nginx hay. Si un atacante supiera la versión, buscaría sus fallos conocidos.
- **`gzip`**: menos bytes por la red. `text/html` no hace falta ponerlo, nginx ya lo comprime siempre.
- **`log_format detallado`**: el formato del log. Lleva al final `$request_time`, lo que tarda cada petición. Joaquín lo usa en su análisis.

### 3.2 Redirección de HTTP a HTTPS (puerto 8080)

```nginx
server {
    listen       127.0.0.1:8080;
    server_name  publica.localhost;
    return 301 https://host:8443request_uri;
}
```

- **301** significa "movido para siempre": el navegador se lo apunta y la próxima vez va directo a HTTPS.
- ⚠️ **Ojo:** a esa línea le faltan los `$`. Tal como está, redirige a la dirección literal `https://host:8443request_uri`. Lo correcto sería `return 301 https://$host:8443$request_uri;`. La prueba sale OK porque solo mira que el código sea 301, no a dónde manda. Si el profe abre la web en claro en el navegador, la redirección no funcionará. Hablad antes de la presentación sobre si lo arregláis.

### 3.3 La web pública con HTTPS (puerto 8443)

```nginx
server {
    listen       127.0.0.1:8443 ssl;
    server_name  publica.localhost;

    ssl_certificate      publica.crt;
    ssl_certificate_key  publica.key;
    ssl_protocols        TLSv1.2 TLSv1.3;     # solo las versiones seguras
    ssl_ciphers          HIGH:!aNULL:!MD5;    # cifrados fuertes; fuera los débiles

    add_header Strict-Transport-Security "max-age=31536000";  # HSTS
    add_header X-Content-Type-Options "nosniff";
    add_header X-Frame-Options "SAMEORIGIN";

    root   sitios/publica;
    index  index.html;
    access_log  ../trabajo1/logs/publica.log  detallado;
    error_page 404             /404.html;
    error_page 500 502 503 504 /50x.html;
    ...
}
```

| Cabecera | Para qué sirve |
|---|---|
| `Strict-Transport-Security` (HSTS) | Durante un año (31536000 s), el navegador solo entra por HTTPS a esta web |
| `X-Content-Type-Options: nosniff` | El navegador no "adivina" el tipo de un fichero: usa el `Content-Type` que se le manda |
| `X-Frame-Options: SAMEORIGIN` | Nadie puede meter nuestra web en un `<iframe>` de otra (protege del *clickjacking*) |

- **`server_name`**: con él nginx sabe a qué `server` va cada petición. Mira la cabecera **Host** que manda el navegador.
- **`.localhost`**: el navegador y curl entienden que todo lo que acaba en `.localhost` es este equipo. Así no hace falta tocar el fichero `hosts`, que pide permisos de administrador.
- **`error_page`**: en vez de la página de error de nginx, salen las nuestras.
- **Las rutas relativas** (`sitios/publica`, `publica.crt`, `../trabajo1/logs/...`) se buscan desde la carpeta de nginx, `C:\daw\nginx`. Por eso los logs acaban en `C:\daw\trabajo1\logs\`.

### 3.4 Las zonas (paso 6)

```nginx
location /socios/ {
    auth_basic            "Zona de abonados";     # el texto que sale al pedir usuario
    auth_basic_user_file  usuarios.txt;
}

location /admin/ {
    stub_status;          # estado de nginx: "Active connections: ..."
    allow 127.0.0.1;
    deny  all;
}

location /oficina/ {
    allow 192.168.1.0/24;
    deny  all;
}
```

- **`/socios/`**: sin usuario da **401**. Con `lucia:palomitas` da **200**. Con una contraseña mala, **401** otra vez.
- **`/admin/`**: `allow` y `deny` se miran **en orden** y gana el primero que encaja. Desde 127.0.0.1 entras, desde cualquier otro sitio no.
- **`/oficina/`**: solo la red `192.168.1.0/24`, es decir, de 192.168.1.0 a 192.168.1.255 (el `/24` deja fijos los tres primeros números). Desde este equipo da **403**.
- **¿Por qué la ruta es `/socios/` si son abonados?** Para que coincida con la guía y con las pruebas. Para el cliente siguen siendo abonados.

### 3.5 Las descargas (paso 7)

```nginx
server {
    listen       127.0.0.1:8080;
    server_name  descargas.localhost;
    root   sitios/descargas;
    access_log  ../trabajo1/logs/descargas.log  detallado;
    autoindex            on;      # lista los ficheros de la carpeta ("Index of /")
    autoindex_exact_size off;     # tamaños en KB/MB, no en bytes
    autoindex_localtime  on;      # la hora del equipo, no la UTC
}
```

### 3.6 El servidor por defecto: el 444 (paso 4)

```nginx
server {
    listen       127.0.0.1:8080 default_server;
    server_name  _;
    return 444;
}
```

- Si el nombre no es ninguno de los nuestros (por ejemplo `otro.localhost`), cae aquí.
- **444** no es un código HTTP de verdad: es un código propio de nginx que **cierra la conexión sin contestar**. curl lo ve como `000`.
- Sirve para no dar información a quien llega con un nombre que no es el nuestro, por ejemplo un robot que va probando IPs.

---

## 4. Las páginas

Todas tienen la misma estructura: el `<nav>` con Portada, Programación, Sedes y Abonados, un `<h1>` y un párrafo. Todas cargan `/estilo.css`.

```html
<nav><a href="/">Portada</a> | <a href="/programacion.html">Programacion</a> |
     <a href="/sedes.html">Sedes</a> | <a href="/socios/">Abonados</a></nav>
<h1>Error 404</h1>
<p>Esa pelicula no esta en la cartelera</p>
```

- El `estilo.css` es sencillo: fondo crema (`#fdf6e3`), títulos en rojo (`#b33`) y menú negro con enlaces amarillos.
- **Las rutas empiezan por `/`** (`/estilo.css`). Así el CSS carga también desde `/socios/` y desde la página de error de cualquier ruta.
- **Las frases de error van sin tildes** para que se vean bien en Git Bash y para que el `grep` de las pruebas las encuentre.

---

## 5. El certificado (paso 5)

```bash
openssl req -x509 -nodes -newkey rsa:2048 -days 365 -subj "//CN=publica.localhost" \
  -keyout nginx/conf/publica.key -out nginx/conf/publica.crt
```

| Trozo | Qué hace |
|---|---|
| `req -x509` | Crea directamente un certificado **autofirmado**, en lugar de una petición para una autoridad |
| `-nodes` | La clave sin contraseña, para que nginx pueda arrancar solo |
| `-newkey rsa:2048` | Una clave RSA nueva de 2048 bits |
| `-days 365` | Válido un año |
| `-subj "//CN=publica.localhost"` | El nombre del sitio. La doble `//` es por Git Bash en Windows: con una sola, Git Bash lo convertiría en una ruta |

- **Autofirmado** = lo hemos firmado nosotros. Por eso el navegador avisa y curl necesita `-k`.
- **`.crt`** es la parte pública, la que se manda a los clientes. **`.key`** es la privada: no se comparte nunca y no se sube a git.
- **Caducidad:** `openssl x509 -in nginx/conf/publica.crt -noout -enddate` muestra la fecha.
- **En producción** se usaría un certificado de **Let's Encrypt**, que es gratis y lo reconocen los navegadores.

---

## 6. Tus procedimientos del manual

**Añadir un abonado**

```bash
echo "nuevo:$(openssl passwd -apr1 clave)" >> nginx/conf/usuarios.txt
cp -r nginx/conf /c/daw/nginx/
cd /c/daw/nginx && ./nginx -t && ./nginx -s reload
```

- `openssl passwd -apr1` cifra la contraseña en el formato que entiende nginx.
- `>>` **añade** al final. Con `>` se **borraría** a los demás abonados.
- `nginx -t` comprueba la configuración. `-s reload` la recarga sin parar el servidor.
- En `usuarios.txt` ya hay un usuario `nuevo` de cuando lo probasteis.

**Renovar el certificado:** la misma orden de `openssl` de antes, copiar a nginx, `nginx -t` y `reload`.

---

## 7. Las pruebas que comprueban lo tuyo

Las escribió Joaquín en `pruebas.sh`. Todas salen OK.

| Prueba | Esperado |
|---|---|
| `http://publica.localhost:8080/` | 301 |
| `/`, `/programacion.html`, `/sedes.html`, `/estilo.css` | 200 |
| `/pagina-inexistente.html` | 404, con "Esa pelicula no esta en la cartelera" |
| gzip, nosniff, X-Frame-Options, HSTS | La cabecera aparece |
| Server sin versión | No sale `nginx/1.x` |
| `/socios/`: sin usuario / `lucia:palomitas` / contraseña mala | 401 / 200 / 401 |
| `/admin/` | 200 y "Active connections" |
| `/oficina/` | 403 |
| `descargas.localhost:8080/` | 200 y "Index of" |
| `otro.localhost:8080/` | 000 (el 444) |

---

## 8. Problemas tuyos que salen en el manual

| Problema | Causa | Solución |
|---|---|---|
| Todos los abonados daban 401 | `usuarios.txt` con saltos de línea de Windows (CRLF) | `sed -i 's/\r$//'` y un `.gitattributes` con `eol=lf` |
| Las descargas daban 404 | Los carteles no se habían subido al repositorio | Crearlos de nuevo y subirlos |

---

## 9. Lo que hacen los demás y dónde se junta con lo tuyo

**Daniel, bloque B (los programas en Python)**

- **La API** (`api/app.py`): Flask con waitress en `127.0.0.1:8000`. Responde a `/api/peliculas`, `/api/peliculas/<n>`, `/api/quien` y `/api/lenta`.
- **Los avisos** (`avisos/avisos.py`): un servicio en `127.0.0.1:8001`.
- **Dónde se junta contigo:** él escribió sus bloques del `nginx.conf` en ficheros aparte (`api.conf.txt` y `avisos.conf.txt`) y **tú los metiste en el `nginx.conf` final**. Son estos:

```nginx
upstream api { server 127.0.0.1:8000; }

location /api/ {
    client_max_body_size 1k;              # más de 1 KB → 413
    proxy_pass http://api;
    proxy_set_header X-Real-IP $remote_addr;   # la IP real del cliente
    ...
}

location = /avisos {                       # "=": solo esa ruta exacta
    auth_basic_user_file usuarios.txt;     # tus mismos abonados
    proxy_pass http://127.0.0.1:8001;
}
```

- `/avisos` usa **tu** `usuarios.txt`. Si la API o los avisos están parados, nginx da 502 y sale **tu** `50x.html`.

**Joaquín, bloque C (scripts, pruebas, nube y manual)**

- `arrancar.sh` copia tu configuración a `C:\daw\nginx`, ejecuta `nginx -t`, arranca todo y pasa las pruebas. `parar.sh` lo para.
- `pruebas.sh` comprueba todo lo de la sección 7.
- `logs/analizar.py` analiza tu `publica.log`. Funciona gracias a tu formato `detallado`.
- El **contenedor Docker** reutiliza tus páginas y tu `estilo.css`, con un `default.conf` que copia tu `server_tokens off`, tu log y tus páginas de error.

---

## 10. Preguntas que te pueden hacer

1. ¿Cómo sabe nginx a qué `server` va cada petición si todos están en el 8080? → Por la cabecera `Host` y el `server_name`.
2. ¿Qué diferencia hay entre 301 y 302? → El 301 es permanente y el navegador lo recuerda. El 302 es temporal.
3. ¿Qué es el 444 y por qué no un 404? → El 444 cierra sin contestar y no da ninguna información.
4. ¿Por qué el navegador dice que la web no es segura? → Porque el certificado es autofirmado.
5. ¿Qué pasa si se pierde la `.key`? → Hay que hacer un certificado nuevo.
6. ¿Qué diferencia hay entre 401 y 403? → 401: falta el usuario o está mal. 403: aunque te identifiques, no tienes permiso.
7. ¿Qué hace cada cabecera de seguridad? → Mira la sección 3.3.
8. ¿Para qué sirve `nginx -t` antes de `reload`? → Si la configuración tiene un error, no se carga y el servidor sigue funcionando con la anterior.
9. ¿Qué es `stub_status`? → Una página con el estado de nginx: conexiones activas, aceptadas y peticiones.

---

## 11. Contexto para pegar en Claude

Copia este bloque, pégalo en Claude y adjunta este archivo y `nginx.conf`.

```text
Soy Rubén, estudiante de 2º de DAW, asignatura Despliegue de Aplicaciones Web.
Con dos compañeros (Daniel y Joaquín) hemos montado en Windows, con nginx 1.30
y Git Bash, el servidor web de un cliente ficticio: el "Festival de Cine de
Verano". Lo tengo que presentar y defender ante el profesor.

Mi parte (bloque A, pasos 3 a 7):
- Las páginas HTML y el CSS de la web pública, y las páginas de error propias
  (404 y 50x).
- El nginx.conf: varios sitios por nombre en el mismo puerto (publica.localhost
  y descargas.localhost), un server por defecto que devuelve 444, gzip,
  server_tokens off y un log_format "detallado".
- Un certificado autofirmado con openssl, HTTPS en el 8443 (TLS 1.2 y 1.3) y
  una redirección 301 desde el 8080. Cabeceras HSTS, nosniff y X-Frame-Options.
- Zonas: /socios/ con auth_basic, /admin/ con stub_status solo para 127.0.0.1
  y /oficina/ solo para 192.168.1.0/24.
- Las descargas con autoindex.
- Juntar en el nginx.conf los bloques de Daniel (/api/ con proxy_pass a un
  upstream Flask en el 8000, y "location = /avisos" a un servicio en el 8001).

Te adjunto mi guía de estudio y el nginx.conf. Quiero que:
1. Me amplíes la explicación de cada directiva, con ejemplos sencillos.
2. Me expliques los conceptos que hay detrás (HTTPS y TLS, certificados,
   virtual hosts, autenticación básica, códigos HTTP).
3. Me hagas preguntas de examen de una en una, como si fueras el profesor,
   y me corrijas.
Explícalo en español y sin dar nada por sabido.
```
