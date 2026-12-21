"""API de OrientAI.

Uso, desde backend/:  uv run uvicorn app.main:app --reload
"""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from google import genai
from slowapi.errors import RateLimitExceeded

from app.adults.catalog import cargar_catalogo
from app.adults.router import router as adults_router
from app.config import Config, limitador, limite_superado
from app.students.router import router as students_router


@asynccontextmanager
async def preparar(app: FastAPI) -> AsyncIterator[None]:
    # Al arrancar: si falta la clave, falla aquí y no en la primera petición.
    app.state.config = Config()
    app.state.gemini = genai.Client(api_key=app.state.config.gemini_api_key.get_secret_value())
    app.state.catalogo = cargar_catalogo()
    yield


app = FastAPI(title="OrientAI", lifespan=preparar)
app.state.limiter = limitador
app.add_exception_handler(RateLimitExceeded, limite_superado)
# Con /api delante, como las llama la web: en Vercel comparten dominio (vercel.json).
app.include_router(students_router, prefix="/api")
app.include_router(adults_router, prefix="/api")
