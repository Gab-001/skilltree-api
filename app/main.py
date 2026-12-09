from fastapi import FastAPI

app = FastAPI(
    title="SkillTree API",
    description="API para gestionar rutas de aprendizaje y habilidades",
    version="0.1.0",
)


@app.get("/")
def inicio():
    return {
        "mensaje": "Bienvenido a SkillTree API",
        "version": "0.1.0",
    }
