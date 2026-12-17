"""Muestra las profesiones más parecidas a otras, para revisar a ojo los embeddings.

Uso, desde backend/:  uv run scripts/05_ver_parecidas.py ["Título" ...]

No llama a Gemini: compara los vectores ya generados.
"""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

PROCESADOS = Path(__file__).resolve().parent.parent / "data" / "processed"
CUANTAS = 8
CONOCIDAS = [
    "Mozo/a de almacén", "Electricista", "Cuidador/a", "Peluquero/a", "Camarero/a", "Desarrollador/a web", "Bombero/a",
]


def main() -> None:
    vectores = np.load(PROCESADOS / "embeddings.npy")
    ids = json.loads((PROCESADOS / "embeddings_meta.json").read_text(encoding="utf-8"))["ids"]
    tabla = pd.read_parquet(PROCESADOS / "profesiones.parquet", columns=["esco_id", "titulo"])
    titulos = tabla.set_index("esco_id")["titulo"].loc[ids].tolist()

    for titulo in sys.argv[1:] or CONOCIDAS:
        if titulo not in titulos:
            sys.exit(f"{titulo}: no está entre las profesiones que se pueden recomendar")
        # Los vectores tienen longitud 1, así que el producto escalar es la similitud coseno.
        parecido = vectores @ vectores[titulos.index(titulo)]
        print(f"\n{titulo}")
        for fila in np.argsort(-parecido)[1 : CUANTAS + 1]:
            print(f"  {parecido[fila]:.3f}  {titulos[fila]}")


if __name__ == "__main__":
    main()
