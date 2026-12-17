"""Mide si la búsqueda encuentra las profesiones esperadas de los perfiles de prueba (decisiones 20 y 23).

Uso, desde backend/:  uv run python -m scripts.evaluar [--ver]

Con --ver enseña también las candidatas de cada perfil. Busca con los textos de data/evaluacion/trabajos_ideales.json.
Solo llama a Gemini (necesita GEMINI_API_KEY en backend/.env) si cambian los textos, el modelo o las dimensiones: los
vectores se guardan en data/interim/.
"""

import asyncio
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from google import genai

from app.adults.embeddings import DIMENSIONES, MODELO, embed, texto_consulta
from app.adults.search import CANDIDATAS, LAMBDA, buscar
from app.config import Config

DATOS = Path(__file__).resolve().parent.parent / "data"
EVALUACION = DATOS / "evaluacion"
PROCESADOS = DATOS / "processed"
CONSULTAS = DATOS / "interim" / "consultas.npz"


def leer_json(ruta: Path):
    return json.loads(ruta.read_text(encoding="utf-8"))


def convertir_consultas(textos: list[str]) -> np.ndarray:
    """Un vector por texto. Usa los guardados si no ha cambiado nada."""
    clave = hashlib.sha256(json.dumps([MODELO, DIMENSIONES, textos]).encode()).hexdigest()
    if CONSULTAS.exists():
        with np.load(CONSULTAS) as fichero:
            if str(fichero["clave"]) == clave:
                return fichero["vectores"]

    print(f"Convierto {len(textos)} consultas con Gemini")
    cliente = genai.Client(api_key=Config().gemini_api_key.get_secret_value())
    vectores = asyncio.run(embed(cliente, textos))
    CONSULTAS.parent.mkdir(parents=True, exist_ok=True)
    np.savez(CONSULTAS, clave=clave, vectores=vectores)
    return vectores


def main() -> None:
    perfiles = leer_json(EVALUACION / "perfiles.json")
    ideales = leer_json(EVALUACION / "trabajos_ideales.json")
    vectores = np.load(PROCESADOS / "embeddings.npy")
    ids = leer_json(PROCESADOS / "embeddings_meta.json")["ids"]
    tabla = pd.read_parquet(PROCESADOS / "profesiones.parquet", columns=["esco_id", "titulo", "nivel"])
    tabla = tabla.set_index("esco_id").loc[ids]
    titulos, niveles = tabla["titulo"].tolist(), tabla["nivel"].tolist()
    consultas = convertir_consultas([texto_consulta(ideales[perfil["id"]]) for perfil in perfiles])

    print(f"{CANDIDATAS} candidatas, λ={LAMBDA}")
    recalls, encontrados, total = [], 0, 0
    for perfil, consulta in zip(perfiles, consultas, strict=True):
        filas = buscar(consulta, vectores, niveles, perfil["peticion"]["acepta_formacion"])
        candidatas = [titulos[fila] for fila in filas]
        grupos = perfil["esperadas"]
        # Un grupo se acierta si sale al menos una de sus profesiones (decisión 20).
        faltan = [nombre for nombre, esperadas in grupos.items() if not set(esperadas) & set(candidatas)]
        aciertos = len(grupos) - len(faltan)
        recalls.append(aciertos / len(grupos))
        encontrados += aciertos
        total += len(grupos)

        print(f"\n{perfil['id']}: {aciertos}/{len(grupos)}")
        if faltan:
            print(f"  Faltan: {', '.join(faltan)}")
        # Solo es un aviso: las rechazadas las quita después la llamada 2 a Gemini.
        if rechazadas := [titulo for titulo in candidatas if titulo in perfil["rechazadas"]]:
            print(f"  Rechazadas entre las candidatas: {', '.join(rechazadas)}")
        if "--ver" in sys.argv[1:]:
            print(f"  Candidatas: {' | '.join(candidatas)}")

    print(f"\nTotal: {encontrados}/{total} grupos. Recall medio por perfil: {np.mean(recalls):.2f}")


if __name__ == "__main__":
    main()
