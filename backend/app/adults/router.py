"""Ruta de la recomendación de adultos (decisiones 5 y 25)."""

from fastapi import APIRouter, HTTPException, Request

from app.adults.recommend import recomendar
from app.adults.schemas import Peticion, Resultado
from app.config import limitador
from app.gemini import GeminiNoDisponible

router = APIRouter(prefix="/adultos", tags=["adultos"])


@router.post(
    "/recomendar",
    responses={429: {"description": "Demasiadas peticiones"}, 503: {"description": "Gemini falla o tarda demasiado"}},
)
@limitador.limit("5/minute;20/day")
async def recomendar_profesiones(request: Request, peticion: Peticion) -> Resultado:
    estado = request.app.state
    try:
        return await recomendar(estado.gemini, estado.config.gemini_modelo, estado.catalogo, peticion)
    except GeminiNoDisponible:
        raise HTTPException(503, "La recomendación no está disponible") from None
