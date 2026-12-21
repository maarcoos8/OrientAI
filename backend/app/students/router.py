"""Ruta de la recomendación de estudiantes (decisiones 12 y 17)."""

from fastapi import APIRouter, HTTPException, Request

from app.config import limitador
from app.gemini import GeminiNoDisponible
from app.students.gemini import interpretar
from app.students.schemas import Recomendacion, Respuestas
from app.students.scoring import recomendar_ramas

router = APIRouter(prefix="/estudiantes", tags=["estudiantes"])


@router.post(
    "/recomendar",
    responses={429: {"description": "Demasiadas peticiones"}, 503: {"description": "Gemini falla o tarda demasiado"}},
)
@limitador.limit("10/minute;20/day")
async def recomendar(request: Request, respuestas: Respuestas) -> Recomendacion:
    estado = request.app.state
    try:
        lectura = await interpretar(estado.gemini, estado.config.gemini_modelo, respuestas)
    except GeminiNoDisponible:
        raise HTTPException(503, "El análisis no está disponible") from None
    return Recomendacion(ramas=recomendar_ramas(lectura, respuestas))
