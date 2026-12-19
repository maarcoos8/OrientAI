"""Recorrido completo de una recomendación de adultos (decisión 9). No conoce la API."""

import asyncio
import logging
from collections import Counter
from collections.abc import Sequence

from google import genai
from google.genai import types

from app.adults.catalog import Catalogo, Profesion
from app.adults.embeddings import embed, texto_consulta
from app.adults.gemini import describir_trabajo_ideal, elegir
from app.adults.schemas import Peticion, Recomendacion, Respuestas, Resultado, Seleccion
from app.adults.search import buscar
from app.gemini import GeminiNoDisponible, fallos_de_gemini

logger = logging.getLogger(__name__)

SEGUNDOS_MAXIMOS = 30  # para todo el recorrido, incluido el reintento (decisión 5)
MAX_RECOMENDACIONES = 8
MAX_POR_FAMILIA = 3  # para que no salgan seis variantes del mismo trabajo (decisión 29)
CIFRAS_FAMILIA = 3  # las primeras del grupo ISCO: con 4, los montadores se reparten en tres grupos
INTENTOS = 2
PENSAMIENTO = types.ThinkingLevel.MINIMAL  # pensar más no mejora y tarda más (decisión 24)


def comprobar(
    seleccion: Seleccion, candidatas: Sequence[Profesion], max_por_familia: int = MAX_POR_FAMILIA
) -> list[Recomendacion]:
    """Solo las elegidas que están en la lista, la persona no ha hecho ya y no chocan con lo que pide, sin repetir.

    Es lo que impide que Gemini recomiende algo inventado o que él mismo ha descartado. También deja pocas de cada
    familia: Gemini elige más de las que se enseñan, y las siguientes ocupan el hueco.
    """
    vistas = set(seleccion.ya_hechas)
    por_familia: Counter[str] = Counter()
    recomendaciones = []
    for elegida in seleccion.elegidas:
        if elegida.choca or elegida.numero in vistas or not 1 <= elegida.numero <= len(candidatas):
            continue
        vistas.add(elegida.numero)
        profesion = candidatas[elegida.numero - 1]
        familia = profesion.isco[:CIFRAS_FAMILIA]
        if por_familia[familia] == max_por_familia:
            continue
        por_familia[familia] += 1
        recomendaciones.append(
            Recomendacion(
                esco_id=profesion.esco_id,
                titulo=profesion.titulo,
                nivel=profesion.nivel,
                explicacion=elegida.explicacion,
            )
        )
    return recomendaciones[:MAX_RECOMENDACIONES]


async def buscar_candidatas(
    cliente: genai.Client, catalogo: Catalogo, trabajo_ideal: str, acepta_formacion: bool
) -> list[Profesion]:
    with fallos_de_gemini():
        vectores = await embed(cliente, [texto_consulta(trabajo_ideal)])
    filas = buscar(vectores[0], catalogo.vectores, catalogo.niveles, acepta_formacion)
    return [catalogo.profesiones[fila] for fila in filas]


async def seleccionar(
    cliente: genai.Client,
    modelo: str,
    respuestas: Respuestas,
    candidatas: Sequence[Profesion],
    pensamiento: types.ThinkingLevel = PENSAMIENTO,
) -> Resultado:
    """Llamada 2 y su comprobación. Se repite una vez si no queda ninguna profesión válida."""
    for _ in range(INTENTOS):
        seleccion = await elegir(cliente, modelo, respuestas, candidatas, pensamiento)
        if recomendaciones := comprobar(seleccion, candidatas):
            return Resultado(resumen=seleccion.resumen, recomendaciones=recomendaciones)
        logger.warning("Gemini no ha elegido ninguna profesión válida")
    raise GeminiNoDisponible


async def recomendar(cliente: genai.Client, modelo: str, catalogo: Catalogo, peticion: Peticion) -> Resultado:
    try:
        async with asyncio.timeout(SEGUNDOS_MAXIMOS):
            trabajo_ideal = await describir_trabajo_ideal(cliente, modelo, peticion.respuestas)
            candidatas = await buscar_candidatas(cliente, catalogo, trabajo_ideal, peticion.acepta_formacion)
            return await seleccionar(cliente, modelo, peticion.respuestas, candidatas)
    except TimeoutError:
        logger.warning("La recomendación ha tardado más de %s s", SEGUNDOS_MAXIMOS)
        raise GeminiNoDisponible from None
