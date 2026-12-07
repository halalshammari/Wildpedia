from fastapi import FastAPI
from encyclopedia.species_api import router as species_router

app = FastAPI(
    title="Wildpedia API",
    description="AI-Powered Animal Identification "
                "and Information System",
    version="1.0.0"
)

app.include_router(species_router)


@app.get("/")
def home():
    return {"message": "Welcome to Wildpedia API"}