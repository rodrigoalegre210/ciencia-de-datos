### Entornos virtuales

Un venv es una carpeta con su propio Python y su propio pip, aislada del resto de tu máquina. Cada proyecto tiene el suyo. Así, un proyecto puede usar scikit-learn 1.5 y otro proyecto nuevo usar 1.7.2 sin pelearse. Con todo global, eso te es imposible. Es exactamente la misma idea que Docker (aislamiento y reproducibilidad), pero a nivel de librerías de Python en tu máquina.

**Los comandos en Windows**:

cd mi-proyecto
python -m venv .venv            # crea el entorno (carpeta .venv)
.venv\Scripts\activate          # LO ACTIVÁS -> el prompt pasa a mostrar (.venv)
pip install fastapi uvicorn     # ahora pip instala ACÁ, no en el global
pip freeze > requirements.txt
deactivate                      # cuando terminás

Tres cosas prácticas: la carpeta .venv NUNCA VA EN EL Git (ponela en el .gitignore; lo que se versiona es el requirements.txt). Si el prompt no muestra (.venv), no está activado y estás instalando global otra vez. Y en VSCode, después de crear el entorno, apretá Ctrl+Shift+P -> "Python:Select Interpreter" -> elegí el del .venv; así los notebooks y la terminal integreda lo usan solos.

# Lección 7 - FastAPI

Venís usando FastAPI por patrón: path params tipados, BaseModel, lifespan. Ahora las piezas que faltan.

1. Request body con Pydantic (POST). Hasta ahora tus datos entraban por la URL (suma/7/5) o como una lista simple. Un body real es un JSON estructurado: declarás un BaseModel como parámetro y FastAPI lo parsea y valida solo.

class ClienteIn(BaseModel):
    nombre: str = Field(..., min_length=2, max_length=50)
    edad: int = Field(..., ge=18, le=100)       # ge = mayor o igual, le = menor o igual
    plan: Literal["basico", "premium"] = "basico"   # solo esos 2 valores: default "basico"

Mirá lo que pasó cuando mandé datos inválidos (nombre "X", edad 15, plan "gold"): FastAPI devolvió un 422 listando los tres erroes a la vez, cada uno con su ubiación (loc), el tipo de error y el valor recibido. String should have at least 2 characters, Input should be greater than or equal to 18, Input should be 'basico' or 'premium'. Vos no escribiste ni un if: eso es Pydantic. El Literal es especialmente útil - restringe a un conjunto cerrado de valores.

2. response_model - el que más te va a servir. Define qué devuelve el endpoint, y filtra todo lo demás. Fijate el contraste en esta salida:

POST /clientes    -> {"id":2,"nombre":"Ana","plan":"basico"}          <- sin edad ni email
GET  /clientes?...-> {...,"nombre":"Rodrigo","edad":30,"email":"r@test.com",...}  <- todo

El primero tiene response_model=ClientOut y por eso oculta edad y email. El segundo no lo tiene, y no filtró nada. Esto es una herramienta de seguirdad: evita que se te escapen campos sensibles (hashes de contraseña, datos personales) por devolver el objeto entero sin pensar.

3. **Códigos de estado**. Por defecto FastAPI devuelve 200, pero crear un recurso debe devolver 201 Created. Se declara en el decorador:

@app.post("/clientes", response_model=ClientOut, status_code=status.HTTP_201_CREATED)

4. HTTPException - errores propios. Cuando el cliente no existe, no querés devolver null como un 200: querés un 404.

raise HTTPExceptio(status_code = 404, detail=f"Cliente {client_id} no existe")

Salida real: HTTP/1.1 404 Not Found + {"detail": "Cliente 99 no existe"}. Notá que es raise, no return.

5. Query params. Son los que van despues del ?. La regla de FastAPI es elegante: si el parámetro está en la rtua ({}), es path param; si no, es query param.

@app.get("/clientes")

def listar_clientes(plan: str | None = None, limite: int = 10): # ?plan=premium&limite=5

plan: str | None = None lo hace opcional; limite: int = 10 le da un default.

### Caso a resolver con entorno virutal desde cero

Carpeta nueva (ej: FastAPI/productos-api/). El paso 1 es el más importante porque nunca lo hiciste:

1. Creá y activá un venv: python -m venv .venv -> .venv\Scripts\activate. Verificá que el prompt muestre (.venv). Instalá ahí fastapi y uvicorn, y generá el requirements.txt con pip freeze. Comparalo mentalmente con tu Python global
2. API de productos con estos endpoints:
    * POST /productos -> recibe un body con nombre (str, mínimo 3 caracteres), precio (float, mayor que 0 - usá gt=0), stock (int, ≥ 0) y categoria (Literal con "electronica", "ropa", "alimentos"). Devuelve 201 y un response_model que exponsa solo id, nombre y precio (que el stock quede oculto).
    * GET /productos/{producto_id} -> devuelve el producto, o 404 con HTTPException si no existe.
    * GET /productos -> con query params categoria (opcional) y limite (default 10).
3. Probá todo en /docs: creá dos productos, pedí uno que no existe (404), filtrá por categoría, y mandá un producto inválido (precio negativo y categoría inexistente) para ver el 422 con los erroes.