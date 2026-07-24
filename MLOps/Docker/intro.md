El problema que Docker resuelve es el clásico "en mi máquina funciona". Tu app depende de una versión puntual de Puthon, de librerías, de cosas del sistema operativo. En tu computadora están; en el servidor de producción, quizás no, o en otra versión. Un contenedor empaqueta tu app + sus dependencias exactas + una porción mínima del sistema operativo en una sola unidad portable y reproducible. Si corre en el contenedor, corre igual en cualquier otro lado.

La distinción que tenés que fijar desde el día uno es **Imagen vs Contenedor**:

* Una imagen es el molde inmutable: se construye una vez a partir de un Dockerfile y no cambia. Pensala como una clase.
* Un contenedor es una instancia en ejecución de esa imagen. De una imagen podés levantar muchos contenedores. Pensalos como objetos de esa clase.

Y el flujo de trabajo son tres pasos: escribís un Dockerfile (la receta) -> docker build (hornéas la imagen) -> docker run (levantás un contenedor de esa imagen).

Las 4 instrucciones, que son el 90% de cualquier Dockerfile que veas:

FROM python:3.12-slim - todo Dockerfile arranca desde una imagen base. Esta te da un Linux mínimo con Python 3.12 ya instalado. El slim es una variante recortada (menos paquetes del SO, imagen más chica y liviana) frente a la completa.

WORKDIR /app - crea la carpeta /app dentro del contenedor y se para ahí. Todo lo que venga después (COPY, CMD) es relativo a ese directorio.

COPY app.py . - copia tu app.py desde tu carpeta (el "contexto de build") hacia /app dentro de la imagen. Ese "." del final es el destino (el WORKDIR actual).

CMD ["python", "app.py"] - el comando que se ejecuta cuando el contenedor arranca. Esa forma de lista ["...", "..."] es la preferida (se llama *exec form*).

Y los dos comandos del flujo, parado en la carpeta donde están el Dockerfile y el app.py

docker build -t hola-docker . # hornea la imagen y la etiqueta 'hola-docker'. El '.' es el contexto (esta carpeta)

docker run hola-docker # lenvanta un contenedor de esa imagen -> imprime la salida y termina

El build te va a mostrar los pasos (cada instrucción es una "capa") y termina en algo tipo naming to ... hola-docker. El run te imprime exactamente el output que te mostré arriba. Dos comandos más para fijar el modelo mental imagen/contenedor:

docker images # lista tus IMÁGENES (vas a ver 'hola-docker')

docker ps -a # lista tus CONTENEDORES, incluso los que ya terminaron (vas a ver el que corrió y salió)

---

Despues de instalar Docker Desktop, armá lo tuyo de cero (carpeta nueva):

1. Un app.py que imprima la fecha y hora actual (usá datetime) y los primeros 8 números de Fibonacci. Solo librería estándar, nada de pip todavía.
2. Un Dockerfile con las cuatro instrucciones (FROM, WORKDIR, COPY, CMD).
3. Buildeá con tu propio tag: docker build -t fibo-docker .
4. Corré: docker run fibo-docker
5. Mirá tu imagen con docker images y tu contenedor terminado con docker ps -a