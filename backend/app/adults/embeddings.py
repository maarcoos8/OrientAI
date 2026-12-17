"""Embeddings de Gemini: el único sitio que sabe qué modelo se usa (decisiones 1 y 22).

Las profesiones y las consultas tienen que convertirse con el mismo modelo y las mismas dimensiones. Si se cambia
algo de aquí, hay que volver a generar los vectores con scripts/04_generar_embeddings.py.
"""

from collections.abc import Iterable, Sequence

import numpy as np
from google import genai
from google.genai import types

MODELO = "gemini-embedding-2"
DIMENSIONES = 768
MAX_COMPETENCIAS = 15  # vienen ordenadas de más específica a más genérica (decisión 16)

# Gemini se satura a menudo (error 503): se repite hasta 2 veces más, con 1 s de espera (decisión 24).
REINTENTOS = types.HttpOptions(
    retry_options=types.HttpRetryOptions(attempts=3, initial_delay=1, exp_base=1, jitter=0, http_status_codes=[503])
)


def texto_profesion(
    titulo: str, alternativos: Iterable[str], descripcion: str, competencias: Sequence[str]
) -> str:
    """Lo que se convierte de cada profesión. "title: … | text: …" es el formato que pide el modelo."""
    partes = [f"Descripción: {descripcion}", f"Tareas y competencias: {', '.join(competencias[:MAX_COMPETENCIAS])}."]
    if nombres := ", ".join(alternativos):
        partes.insert(0, f"También llamado: {nombres}.")
    return f"title: {titulo} | text: " + "\n".join(partes)


def texto_consulta(trabajo_ideal: str) -> str:
    """Lo que se convierte para buscar profesiones, en el formato que pide el modelo."""
    return f"task: search result | query: {trabajo_ideal}"


async def embed(cliente: genai.Client, textos: Sequence[str]) -> np.ndarray:
    """Un vector de longitud 1 por texto, en el mismo orden."""
    respuesta = await cliente.aio.models.embed_content(
        model=MODELO,
        # Cada texto en su propio Content: con una lista de textos, el modelo devuelve un solo vector para todos.
        contents=[types.Content(parts=[types.Part.from_text(text=texto)]) for texto in textos],
        config=types.EmbedContentConfig(output_dimensionality=DIMENSIONES, http_options=REINTENTOS),
    )
    vectores = np.array([embedding.values for embedding in respuesta.embeddings or []], dtype=np.float32)
    if vectores.shape != (len(textos), DIMENSIONES):
        raise ValueError(f"Se esperaban {len(textos)} vectores de {DIMENSIONES} y han llegado: {vectores.shape}")
    return vectores / np.linalg.norm(vectores, axis=1, keepdims=True)
