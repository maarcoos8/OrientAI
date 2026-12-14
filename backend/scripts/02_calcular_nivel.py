"""Asigna a cada profesión su nivel de estudios y su título neutro.

Uso, desde backend/:  uv run scripts/02_calcular_nivel.py

Lee data/interim/esco.parquet y las tablas de data/manual/, que se corrigen a mano:
- niveles_isco.csv: nivel de cada grupo ISCO.
- niveles_excepciones.csv: profesiones que no siguen a su grupo.
- titulos_corregidos.csv: títulos que no se pueden formar solos, repetidos o con erratas.

Escribe data/processed/profesiones.parquet.
"""

import unicodedata
from pathlib import Path

import pandas as pd

DATOS = Path(__file__).resolve().parent.parent / "data"
ORIGEN = DATOS / "interim" / "esco.parquet"
MANUAL = DATOS / "manual"
DESTINO = DATOS / "processed" / "profesiones.parquet"

EXCLUIDA = "excluida"  # la profesión no entra en el catálogo
NIVELES = {"directo", "con_experiencia", "con_fp", "oposicion", "requiere_universidad", EXCLUIDA}
COLUMNAS = ["esco_id", "titulo", "alternativos", "descripcion", "competencias", "isco", "nivel", "version_esco"]


def leer_manual(nombre: str, clave: str, valor: str) -> pd.Series:
    """Lee una tabla de data/manual/ como una serie: clave -> valor."""
    tabla = pd.read_csv(MANUAL / nombre, dtype=str, keep_default_na=False)
    if tabla[clave].duplicated().any():
        raise ValueError(f"{nombre}: hay valores repetidos en {clave}")
    return tabla.set_index(clave)[valor]


def comprobar_ids(nombre: str, correcciones: pd.Series, profesiones: pd.DataFrame) -> None:
    """Detecta las correcciones que se quedan sin efecto, por ejemplo al cambiar de versión de ESCO."""
    desconocidos = correcciones.index.difference(profesiones["esco_id"])
    if len(desconocidos):
        raise ValueError(f"{nombre}: ids que no están en ESCO: {list(desconocidos)}")


def calcular_niveles(profesiones: pd.DataFrame) -> pd.Series:
    """Nivel de la excepción, si la hay; si no, el del grupo ISCO."""
    por_grupo = leer_manual("niveles_isco.csv", "isco", "nivel")
    excepciones = leer_manual("niveles_excepciones.csv", "esco_id", "nivel")
    comprobar_ids("niveles_excepciones.csv", excepciones, profesiones)

    niveles = profesiones["esco_id"].map(excepciones).fillna(profesiones["isco"].map(por_grupo))
    if niveles.isna().any():
        raise ValueError(f"Grupos ISCO sin nivel: {sorted(profesiones.loc[niveles.isna(), 'isco'].unique())}")
    if desconocidos := set(niveles) - NIVELES:
        raise ValueError(f"Niveles que no existen: {desconocidos}")
    return niveles


def sin_tildes(texto: str) -> str:
    return "".join(letra for letra in unicodedata.normalize("NFD", texto) if letra != "́")


def unir_palabra(masculina: str, femenina: str) -> str | None:
    """"mozo" y "moza" -> "mozo/a". None si no son la misma palabra en los dos géneros."""
    if masculina == femenina:
        return masculina
    # "jefe" -> "jefa", "vendedor" -> "vendedora", "patrón" -> "patrona"
    raiz = masculina[:-1] if masculina.endswith(("o", "e")) else masculina
    return f"{masculina}/a" if sin_tildes(femenina) == sin_tildes(raiz) + "a" else None


def formar_titulo(titulo: str) -> str | None:
    """"mozo de almacén/moza de almacén" -> "Mozo/a de almacén". None si hay que corregirlo a mano."""
    formas = [forma.split() for forma in titulo.split("/")]
    if len(formas) == 1:
        palabras = formas[0]
    elif len(formas) == 2 and len(formas[0]) == len(formas[1]):
        palabras = [unir_palabra(*pareja) for pareja in zip(*formas, strict=True)]
    else:
        return None
    if None in palabras:
        return None
    neutro = " ".join(palabras)
    return neutro[0].upper() + neutro[1:]


def calcular_titulos(profesiones: pd.DataFrame) -> pd.Series:
    corregidos = leer_manual("titulos_corregidos.csv", "esco_id", "titulo")
    comprobar_ids("titulos_corregidos.csv", corregidos, profesiones)

    titulos = profesiones["esco_id"].map(corregidos).fillna(profesiones["titulo"].map(formar_titulo))
    if titulos.isna().any():
        pendientes = profesiones.loc[titulos.isna(), ["esco_id", "titulo"]].to_string(index=False)
        raise ValueError(f"Títulos que hay que añadir a titulos_corregidos.csv:\n{pendientes}")
    return titulos


def main() -> None:
    esco = pd.read_parquet(ORIGEN)
    tabla = esco.assign(nivel=calcular_niveles(esco), titulo=calcular_titulos(esco))
    tabla = tabla.loc[tabla["nivel"] != EXCLUIDA, COLUMNAS].reset_index(drop=True)

    DESTINO.parent.mkdir(parents=True, exist_ok=True)
    tabla.to_parquet(DESTINO, index=False)

    print(f"{len(tabla)} profesiones guardadas en {DESTINO} ({len(esco) - len(tabla)} excluidas)")
    print("Por nivel:", tabla["nivel"].value_counts().to_dict())


if __name__ == "__main__":
    main()
