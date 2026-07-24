El problema: tu serve.py carga models:/churn-gbm-serve@champion. Pero esa URI necesita el registro de MLflow - el mlflow.db y los archivos de artefactos. En un contenedor recién horneado, nada de eso existe. No hay mlflow.db, no hay mlruns/. Si metieras tu serve.py tal cual en una imagen, load_model explotaría al arrancar porque no encuentra el registro.

La solución limpia y profesional: exportás el modelo champion a una carpeta autocontenida, y horneás esa carpeta dentro de la imagen. El código de serving carga desde una ruta local - sin registro, sin sqlite, sin MLflow tracking en runtime. Así el mundo de experimentación (registro, alias) queda separado del mundo de serving (una imagen chica que solo tiene el modelo + el código).

Lección 6 - Dockerizar el modelo de ML (Docker + FastAPI + MLOps)

La estructura de la carpeta de build es la clave de todo.

churn-api/
--- model/              <- el champion exportado (MLmodel, model.skops, etc.)
--- serve.py            <- la API que carga desde ./model
--- requirements.txt    <- fastapi, uvicorn, mlflow, scikit-learn, skops
--- Dockerfile

Los cambios respecto de la Lección 5:

Primero, en serve.py, la línea que cambia todo:

MODEL_PATH = "model" # carpeta local, NO 'models:/churn-gbm-serve@champion'
ml["model"] = mlflow.sklearn.load_model(MODEL_PATH)

Antes cargabas desde el registro; ahora desde una carpeta que va a estar adentro en la imagen:

Segundo, en el Dockerfile, la instrucción nueva que hornea el modelo en la imagen:

COPY model/ ./model/ # mete la carpeta del modelo dentro de la imagen
COPY serve.py .

Y requirements.txt ahora es más pesado, porque para cargar el modelo la imagen necesita mlflow + scikit-learn + skops, no solo fastapi/uvicorn. De dónde saqué esa lista: del requirements.txt que MLflow metrió adentro del modelo exportado. El modelo te dice qué necesita.

Cómo se genera la carpeta model/ - este es el paso nuevo, exportar el champion:

import mlflow

mlflow.set_tracking_uri("sqlite:///mlflow.db")
mlflow.artifacts.download_artifacts("models:/churn-gbm-serve@champion", dst_path="model")

Eso baja los archivos del champion a una carpeta local. Esa carpeta es lo que horneás.

Los comandos:

docker build -t churn-api .
docker run -d -p 8000:8000 --name churn-api churn-api

Dos avisos sobre qué esperar: el build va a tardar bastante más que los anteriores porque pip install baja mlflow, scikit-learn, pandas, scipy - son cientos de MB. Y la imagen final va a ser grande (más de 1GB tranquilamente). Es normal en imágenes de ML; más adelante se optimiza con mlflow-skinny y multi-stage builds, pero eso es tema de otra lección. Por ahora, que funcione.

Probá con curl:

curl -X POST http://localhost:8000/predict -H "Content-Type: application/json" -d "{\"features\":[0.5,1.2,-0.3,0.8,2.1,-1.0,0.4,1.5]}"

Bale vs mount - el criterio que un senior tiene claro: horneé el modelo dentro de la imagen (bake). La alternativa es montarlo en runtime con volumen (docker run -v /ruta/modelo:/app/model ...), dejándolo afuera. La regla: bake para producción (imagen inmutable y autocontenida, se despliega igual que en cualquier lado), mount para desarrollo (cambiás el modelo sin rebuildear). Para deploy real, bake.

Tu caso:

Ya tenemos chrun-gbm-serve@champion registrado en la maquina por la Lección 3. Dockerizalo entero, de cero, en una nueva carpeta.

1. Exportá tu champion a una carpeta model/ con mlflow.artifacts.download_artifacts(...)
2. Escribí serve.py que cargue desde la carpeta local model (con lifespan, /health y /predict validando 8 features).
3. requirements.txt con fastapi, uvicorn, mlflow, scikit-learn, skops (pineados).
4. Dockerfile con el patrón: requirements -> pip install -> COPY model/ ./model/ -> COPY serve.py . -> EXPOSE -> CMD con 0.0.0.0
5. Buildeá  (docker build -t churn-api .), corré detached con puerto (docker run -d -p 8000:8000 --name churn-api churn-api).
6. Verificá: docker ps (en Up), docker logs churn-api (tiene que decir "Modelo cargado desde carpeta local"), y un POST /predict que devuelva prediction + probability_churn.