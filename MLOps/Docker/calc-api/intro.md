En la lección anterior (fibo-docker), tu app no tenía dependecias (solo librerías estándar) y arrancaba, imprimía y moría. Una API real cambia dios cosas: necesitas librerías que hay que instalar dentro de la imagen (FastAPI, uvicorn), y no muere: queda viva escuchando requests. Eso trae tres conceptos nuevos: instalar dependencias, abrir un puerto, y manejar un contenedor que se queda corriendo.

La app nativa ya te muestra qué sirve:

GET /health             -> {"status": "ok"}
GET /saludo/Rodrigo     -> {"mensaje": "Hola, Rodrigo, desde adentro del contenedor"}

El Dockerfile, mirando solo lo nuevo respecto de la 4:

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
EXPOSE 8000
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]

Cuatro cosas para entender bien:

El orden requirements -> pip install -> código no es capricho. Acordate de lo que viste en el build de la 4: cada instrucción es una capa cacheada. Las dependencias cambian poco; tu código cambia todo el tiempo. Si copiás requirements.txt e instalás antes de copiar app.py, esa capa de instalación queda cacheada y mañana, cuando cambies el código y rebuildees, Docker reusa la instalación (que es lo lento) y solo rehace desde el COPY app.py. Si hicieras COPY . . de una, cualquier cambio en el código invalidará el cache y reinstalarías todo cada vez. Este es el patrón de oro de los Dockerfiles de Python.

RUN VS CMD son distintos. RUN se ejecuta al construir la imagen (instalar cosas, una vez). CMD se ejecuta al arrancar el contenedor (levantar el server, cada vez que corrés). No los confundas.

--host 0.0.0.0 es crítico, y es el error #1 de los principiantes. Adentro del contenedor, 127.0.0.1 significa "solo yo, acá adentro" inalcanzable desde afuera. 0.0.0.0 significa "escuchá en todas las interfaces", que es lo que permite que el puerto mapeado funcione. Si algún día dockerizás una API y "no responde aunque el contenedor corre", el 90% de las veces es esto.

EXPOSE 8000 documenta, no publica. Es un cartelito que dice "esta imagen usa el puerto 8000". La publicación real la hacés al correr, con -p.

Los comandos, con flags nuevos:

docker build -t saludador .
docker run -d -p 8000:8000 --name saludador saludador

* -d (detached): corre en segundo plano y te devuelve la terminal. Como el server vive para siempre, no querés que te bloquee la consola.
* -p 8000:8000 (publish): mapea PUERTO_HOST:PUERTO_CONTENEDOR. El de la izquierda es el de tu Windows, el de la derecha el de adentro del contenedor. Sin esto, la API es inalcanzable aunque el contenedor corra.
* --name saludador: le ponés nombre vos, así no te toca uno random.

Tu caso para resolver

Dockerizá tu propia mini-API con dependencias, de cero, en una carpeta nueva.

1. app.py: una API FastAPI con /health (devuelve {"status": "ok"}) y un endpoint /suma/{a}/{b} que reciba dos enteros y devuelva {"resultado": a+b}. (Pista. en la firma poné a: int, b: int y FastAPI valida solo que sean enteros.)
2. requirements.txt con fastapi y uvicorn pineados.
3. Dockerfile con el patrón de oro: rquirements -> pip install -> código -> EXPOSE -> CMD con 0.0.0.0
4. Buildeá (docker build -t calc-api .), corré detached con puerto mapeado (docker run -d -p 8000:8000 --name calc-api calc-api).
5. Probá en el navegador: http://localhost:8000/health y http://localhost:8000/suma/7/5
6. Cerrá el ciclo: docker ps (verlo en Up), docker logs calc-api, docker stop calc-api.