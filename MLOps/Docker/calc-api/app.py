from fastapi import FastAPI

app = FastAPI()

@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.get("/suma/{a}/{b}")
def sumar(a: int, b: int):
    return {"resultado": a + b}