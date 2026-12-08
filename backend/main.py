import logging
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError
from authentication.router import router as auth_router
from favorites.router import router as favorites_router
from scan_history.router import router as history_router
from encyclopedia.species_api import router as species_router
from classification.router import router as classification_router

app = FastAPI(
    title="Wildpedia API",
    description="AI-Powered Animal Identification "
                "and Information System",
    version="1.0.0"
)

app.include_router(species_router)
app.include_router(auth_router)
app.include_router(favorites_router)
app.include_router(history_router)
app.include_router(classification_router)


@app.middleware("http")
async def private_responses(request: Request, call_next):
    response = await call_next(request)
    if request.url.path.startswith(("/api/auth", "/api/favorites", "/api/history", "/api/identify")):
        response.headers["Cache-Control"] = "no-store"
    return response


@app.exception_handler(RequestValidationError)
async def invalid_input(request, exc):
    # Do not echo submitted passwords (FastAPI's default errors include input).
    errors = [{"field": str(error["loc"][-1]), "message": error["msg"]}
              for error in exc.errors()]
    return JSONResponse(status_code=422, content={"detail": errors})


@app.exception_handler(SQLAlchemyError)
async def database_unavailable(request, exc):
    # SQL exception strings can include query parameters, hashes and personal data.
    logging.getLogger("wildpedia").error("Database operation failed: %s", type(exc).__name__)
    return JSONResponse(status_code=503, content={"detail": "Unable to complete the request. Please try again."})


@app.get("/")
def home():
    return {"message": "Welcome to Wildpedia API"}
