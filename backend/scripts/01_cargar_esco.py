"""Convierte los CSV de ESCO en una tabla con una fila por profesión.

Uso, desde backend/:  uv run scripts/01_cargar_esco.py

Lee data/raw/esco/ y escribe data/interim/esco.parquet.
"""

from pathlib import Path

import pandas as pd

VERSION_ESCO = "1.2.1"  # los CSV no la indican: cambiarla al descargar otra versión

DATOS = Path(__file__).resolve().parent.parent / "data"
ORIGEN = DATOS / "raw" / "esco"
DESTINO = DATOS / "interim" / "esco.parquet"


def leer_csv(nombre: str) -> pd.DataFrame:
    # Todo como texto: si no, el código ISCO "0110" se convertiría en 110.
    return pd.read_csv(ORIGEN / nombre, dtype=str, keep_default_na=False)


def limpiar(texto: str) -> str:
    """Quita los saltos de línea y los espacios sobrantes."""
    return " ".join(texto.split())


def cargar_profesiones() -> pd.DataFrame:
    """Lee las profesiones. Si un id se repite, se queda con la fila más reciente."""
    return (
        leer_csv("occupations_es.csv")
        .sort_values("modifiedDate")
        .drop_duplicates("conceptUri", keep="last")
        .sort_values("conceptUri")
        .reset_index(drop=True)
    )


def separar_alternativos(titulo: str, alt_labels: str) -> list[str]:
    """Lista de nombres alternativos, sin repetidos ni los que ya están en el título."""
    vistos = {titulo.lower(), *(limpiar(forma).lower() for forma in titulo.split("/"))}
    alternativos = []
    for nombre in map(limpiar, alt_labels.splitlines()):
        if nombre and nombre.lower() not in vistos:
            vistos.add(nombre.lower())
            alternativos.append(nombre)
    return alternativos


def cargar_competencias() -> pd.Series:
    """Competencias esenciales de cada profesión, de más específica a más genérica.

    Una competencia es más específica cuantas menos profesiones la piden.
    """
    relaciones = leer_csv("occupationSkillRelations_es.csv")
    esenciales = relaciones[relaciones["relationType"] == "essential"]

    # `skillLabel` viene en inglés: el nombre en español está en skills_es.csv.
    nombres = leer_csv("skills_es.csv").drop_duplicates("conceptUri").set_index("conceptUri")
    esenciales = esenciales.assign(
        nombre=esenciales["skillUri"].map(nombres["preferredLabel"]).map(limpiar, na_action="ignore"),
        num_profesiones=esenciales.groupby("skillUri")["occupationUri"].transform("nunique"),
    )
    if esenciales["nombre"].isna().any():
        raise ValueError("Hay competencias esenciales que no están en skills_es.csv")

    # El nombre desempata, para que el orden sea siempre el mismo.
    return (
        esenciales.sort_values(["num_profesiones", "nombre"])
        .drop_duplicates(["occupationUri", "nombre"])
        .groupby("occupationUri")["nombre"]
        .agg(list)
    )


def construir_tabla() -> pd.DataFrame:
    profesiones = cargar_profesiones()
    titulos = profesiones["preferredLabel"].map(limpiar)
    return pd.DataFrame(
        {
            "esco_id": profesiones["conceptUri"],
            "titulo": titulos,
            "alternativos": [
                separar_alternativos(titulo, alt)
                for titulo, alt in zip(titulos, profesiones["altLabels"], strict=True)
            ],
            "descripcion": profesiones["description"].map(limpiar),
            "competencias": profesiones["conceptUri"].map(cargar_competencias()),
            "isco": profesiones["iscoGroup"],
            "gran_grupo": profesiones["iscoGroup"].str[0],
            "version_esco": VERSION_ESCO,
        }
    )


def comprobar(tabla: pd.DataFrame) -> None:
    """Detiene el script si la tabla no es válida."""
    errores = {
        "ids repetidos": tabla["esco_id"].duplicated(),
        "sin título": tabla["titulo"] == "",
        "sin descripción": tabla["descripcion"] == "",
        "sin competencias": tabla["competencias"].isna(),
        "código ISCO que no tiene 4 dígitos": ~tabla["isco"].str.fullmatch(r"\d{4}"),
    }
    encontrados = [f"{nombre}: {filas.sum()}" for nombre, filas in errores.items() if filas.any()]
    if encontrados:
        raise ValueError("La tabla de ESCO no es válida. " + "; ".join(encontrados))


def main() -> None:
    tabla = construir_tabla()
    comprobar(tabla)

    DESTINO.parent.mkdir(parents=True, exist_ok=True)
    tabla.to_parquet(DESTINO, index=False)

    competencias = tabla["competencias"].map(len)
    print(f"ESCO {VERSION_ESCO}: {len(tabla)} profesiones guardadas en {DESTINO}")
    print(f"Competencias por profesión: entre {competencias.min()} y {competencias.max()}, mediana {competencias.median():.0f}")
    print(f"Sin nombres alternativos: {(tabla['alternativos'].map(len) == 0).sum()}")
    print("Por gran grupo ISCO:", tabla["gran_grupo"].value_counts().sort_index().to_dict())


if __name__ == "__main__":
    main()
