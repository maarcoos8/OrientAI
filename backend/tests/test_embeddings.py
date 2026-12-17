"""Comprueba la conversión en vectores y los ficheros que genera scripts/04_generar_embeddings.py."""

import asyncio
import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from app.adults.embeddings import DIMENSIONES, MAX_COMPETENCIAS, MODELO, embed, texto_consulta, texto_profesion
from app.adults.search import NIVELES_CON_FORMACION

PROCESADOS = Path(__file__).resolve().parent.parent / "data" / "processed"


class ClienteFalso:
    """Imita cliente.aio.models.embed_content y guarda lo que recibe."""

    def __init__(self, cuantos: int):
        self.vectores = [SimpleNamespace(values=[float(i + 1)] * DIMENSIONES) for i in range(cuantos)]
        self.aio = SimpleNamespace(models=self)

    async def embed_content(self, **peticion):
        self.peticion = peticion
        return SimpleNamespace(embeddings=self.vectores)


def test_texto_profesion():
    competencias = [f"tarea {i}" for i in range(MAX_COMPETENCIAS + 1)]
    texto = texto_profesion("Albañil", ["paleta"], "Construye muros.", competencias)

    assert texto.startswith("title: Albañil | text: También llamado: paleta.\nDescripción: Construye muros.")
    assert f"tarea {MAX_COMPETENCIAS - 1}." in texto
    assert f"tarea {MAX_COMPETENCIAS}" not in texto


def test_texto_profesion_sin_alternativos():
    assert "También llamado" not in texto_profesion("Albañil", [], "Construye muros.", ["colocar ladrillos"])


def test_texto_consulta():
    assert texto_consulta("trabajo en un taller") == "task: search result | query: trabajo en un taller"


def test_embed_separa_los_textos_y_normaliza():
    cliente = ClienteFalso(2)
    vectores = asyncio.run(embed(cliente, ["uno", "dos"]))

    assert [contenido.parts[0].text for contenido in cliente.peticion["contents"]] == ["uno", "dos"]
    assert vectores.shape == (2, DIMENSIONES)
    assert np.allclose(np.linalg.norm(vectores, axis=1), 1)


def test_embed_falla_si_llega_un_solo_vector():
    with pytest.raises(ValueError, match="Se esperaban 2"):
        asyncio.run(embed(ClienteFalso(1), ["uno", "dos"]))


def test_ficheros_generados_cuadran_con_el_catalogo():
    """Si falla, hay que ejecutar scripts/04_generar_embeddings.py."""
    vectores = np.load(PROCESADOS / "embeddings.npy")
    meta = json.loads((PROCESADOS / "embeddings_meta.json").read_text(encoding="utf-8"))
    tabla = pd.read_parquet(PROCESADOS / "profesiones.parquet", columns=["esco_id", "nivel"])
    recomendables = tabla.loc[tabla["nivel"].isin(NIVELES_CON_FORMACION), "esco_id"]

    assert (meta["modelo"], meta["dimensiones"], meta["max_competencias"]) == (MODELO, DIMENSIONES, MAX_COMPETENCIAS)
    assert meta["ids"] == recomendables.tolist()
    assert vectores.shape == (len(meta["ids"]), DIMENSIONES)
    assert np.allclose(np.linalg.norm(vectores, axis=1), 1, atol=1e-4)
