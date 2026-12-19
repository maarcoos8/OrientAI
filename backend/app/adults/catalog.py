"""Profesiones que se pueden recomendar, con sus vectores (decisiones 10 y 22)."""

import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

PROCESADOS = Path(__file__).resolve().parent.parent.parent / "data" / "processed"


@dataclass(frozen=True)
class Profesion:
    esco_id: str
    titulo: str
    alternativos: list[str]
    descripcion: str
    competencias: list[str]
    nivel: str
    isco: str  # grupo profesional, de 4 cifras


@dataclass(frozen=True)
class Catalogo:
    """La fila n de `vectores` es la profesión n."""

    profesiones: list[Profesion]
    vectores: np.ndarray
    niveles: list[str]


def cargar_catalogo() -> Catalogo:
    # El orden de los vectores es el de embeddings_meta.json, no el de la tabla.
    ids = json.loads((PROCESADOS / "embeddings_meta.json").read_text(encoding="utf-8"))["ids"]
    tabla = pd.read_parquet(PROCESADOS / "profesiones.parquet").set_index("esco_id").loc[ids]
    profesiones = [
        Profesion(
            esco_id=esco_id,
            titulo=fila.titulo,
            alternativos=list(fila.alternativos),
            descripcion=fila.descripcion,
            competencias=list(fila.competencias),
            nivel=fila.nivel,
            isco=fila.isco,
        )
        for esco_id, fila in zip(ids, tabla.itertuples(), strict=True)
    ]
    return Catalogo(profesiones, np.load(PROCESADOS / "embeddings.npy"), tabla["nivel"].tolist())
