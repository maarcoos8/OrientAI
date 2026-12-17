"""Convierte en vectores las profesiones que se pueden recomendar.

Uso, desde backend/:  uv run python -m scripts.04_generar_embeddings

Lee data/processed/profesiones.parquet y necesita GEMINI_API_KEY en backend/.env. Escribe en data/processed/:
- embeddings.npy: un vector por fila.
- embeddings_meta.json: cómo se han generado y el esco_id de cada fila.

Guarda lo que va convirtiendo en data/interim/. Si se agota el límite de Gemini (gratis, 1.000 profesiones al día), se
vuelve a ejecutar al día siguiente y sigue por donde iba. Si cambia el texto de una profesión, solo se convierte esa.
"""

import asyncio
import hashlib
import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
from google import genai
from google.genai import errors

from app.adults.embeddings import DIMENSIONES, MAX_COMPETENCIAS, MODELO, embed, texto_profesion
from app.config import Config

DATOS = Path(__file__).resolve().parent.parent / "data"
ORIGEN = DATOS / "processed" / "profesiones.parquet"
HECHOS = DATOS / "interim" / "embeddings_hechos.npz"
VECTORES = DATOS / "processed" / "embeddings.npy"
META = DATOS / "processed" / "embeddings_meta.json"

RECOMENDABLES = {"directo", "con_fp", "oposicion"}  # el resto no se recomienda nunca (decisiones 3 y 21)
LOTE = 50
ESPERA = 60  # segundos: el límite por minuto se renueva en ese tiempo
INTENTOS = 4


def calcular_clave(texto: str) -> str:
    """Cambia si cambia el texto, el modelo o las dimensiones: entonces hay que volver a convertirlo."""
    return hashlib.sha256(f"{MODELO}|{DIMENSIONES}|{texto}".encode()).hexdigest()


def leer_hechos() -> dict[str, np.ndarray]:
    if not HECHOS.exists():
        return {}
    with np.load(HECHOS) as fichero:
        return dict(zip(fichero["claves"].tolist(), fichero["vectores"], strict=True))


def guardar_hechos(hechos: dict[str, np.ndarray]) -> None:
    HECHOS.parent.mkdir(parents=True, exist_ok=True)
    # Primero en otro fichero: si se corta a medias, no se pierde lo anterior.
    temporal = HECHOS.with_name("embeddings_hechos.tmp.npz")
    np.savez(temporal, claves=np.array(list(hechos)), vectores=np.stack(list(hechos.values())))
    temporal.replace(HECHOS)


async def convertir(cliente: genai.Client, textos: list[str]) -> np.ndarray:
    """Convierte un lote. Si se supera el límite por minuto, espera y lo repite."""
    for intento in range(1, INTENTOS + 1):
        try:
            return await embed(cliente, textos)
        except errors.APIError as error:
            # El límite diario ("…PerDay…") no se arregla esperando un minuto.
            if error.code != 429 or "PerDay" in str(error) or intento == INTENTOS:
                raise
            print(f"  límite de Gemini alcanzado, espero {ESPERA} s", flush=True)
            await asyncio.sleep(ESPERA)
    raise AssertionError("no se llega aquí")


async def completar(textos: dict[str, str], hechos: dict[str, np.ndarray]) -> None:
    """Añade a `hechos` los vectores que faltan y los guarda tras cada lote."""
    pendientes = [clave for clave in textos if clave not in hechos]
    print(f"{len(textos)} profesiones, {len(pendientes)} por convertir", flush=True)
    if not pendientes:
        return

    cliente = genai.Client(api_key=Config().gemini_api_key.get_secret_value())
    for inicio in range(0, len(pendientes), LOTE):
        claves = pendientes[inicio : inicio + LOTE]
        try:
            vectores = await convertir(cliente, [textos[clave] for clave in claves])
        except errors.APIError as error:
            sys.exit(f"Faltan {len(pendientes) - inicio}. Vuelve a ejecutarlo más tarde. Gemini ha fallado: {error}")
        hechos.update(zip(claves, vectores, strict=True))
        guardar_hechos(hechos)
        print(f"  {inicio + len(claves)}/{len(pendientes)}", flush=True)


def main() -> None:
    tabla = pd.read_parquet(ORIGEN)
    tabla = tabla[tabla["nivel"].isin(RECOMENDABLES)]
    columnas = tabla[["titulo", "alternativos", "descripcion", "competencias"]]
    textos = [texto_profesion(*fila) for fila in columnas.itertuples(index=False)]
    claves = [calcular_clave(texto) for texto in textos]

    hechos = leer_hechos()
    asyncio.run(completar(dict(zip(claves, textos, strict=True)), hechos))

    np.save(VECTORES, np.stack([hechos[clave] for clave in claves]))
    meta = {
        "modelo": MODELO,
        "dimensiones": DIMENSIONES,
        "max_competencias": MAX_COMPETENCIAS,
        "fecha": date.today().isoformat(),
        "version_esco": tabla["version_esco"].iloc[0],
        "ids": tabla["esco_id"].tolist(),
    }
    META.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{len(claves)} vectores guardados en {VECTORES}")


if __name__ == "__main__":
    main()
