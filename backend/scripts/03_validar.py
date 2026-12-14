"""Comprueba la tabla final de profesiones antes de generar los embeddings.

Uso, desde backend/:  uv run scripts/03_validar.py

Lee data/processed/profesiones.parquet y termina con error si algo no cuadra.
"""

import sys
from pathlib import Path

import pandas as pd

ORIGEN = Path(__file__).resolve().parent.parent / "data" / "processed" / "profesiones.parquet"

# Mínimo de profesiones en cada nivel: si hay menos, algo ha ido mal en las tablas.
MINIMOS = {"directo": 300, "con_fp": 300, "con_experiencia": 50, "oposicion": 10, "requiere_universidad": 300}

# Las dos formas son palabras distintas: no se pueden unir con "/a".
SIN_UNIR = {
    "Actor/actriz", "Actor/actriz de voz en off", "Alcalde/alcaldesa", "Mayordomo/gobernanta de hostelería",
}

# Profesiones conocidas: si alguna cambia de nivel sin querer, se nota aquí.
ESPERADAS = {
    "directo": [
        "Camarero/a", "Cocinero/a", "Albañil", "Fontanero/a", "Soldador/a", "Mozo/a de almacén",
        "Mozo/a de mudanzas", "Reponedor/a", "Cajero/a", "Taxista", "Vigilante de seguridad",
        "Operador/a de carretilla elevadora", "Recepcionista", "Cartero/a", "Soldado de infantería",
    ],
    "con_fp": [
        "Electricista", "Peluquero/a", "Auxiliar de enfermería", "Mecánico/a de vehículos", "Instalador/a de gas",
        "Desarrollador/a web", "Diseñador/a gráfico/a", "Higienista bucodental",
    ],
    "con_experiencia": ["Jefe/a de almacén", "Gerente de tienda", "Capataz de construcción", "Jefe/a de sala"],
    "oposicion": ["Bombero/a", "Agente de policía", "Funcionario/a de prisiones", "Auxiliar judicial"],
    "requiere_universidad": [
        "Médico/a generalista", "Enfermero/a", "Abogado/a", "Arquitecto/a", "Psicólogo/a", "Farmacéutico/a",
        "Veterinario/a general", "Ingeniero/a civil", "Trabajador/a social", "Maestro/a de educación primaria",
    ],
}


def buscar_errores(tabla: pd.DataFrame) -> list[str]:
    titulos = tabla["titulo"]
    filas = {
        "ids repetidos": tabla["esco_id"].duplicated(keep=False),
        "títulos repetidos": titulos.str.lower().duplicated(keep=False),
        "títulos vacíos, sin mayúscula inicial o con espacios de más": ~titulos.map(
            lambda titulo: titulo[:1].isupper() and titulo == " ".join(titulo.split())
        ),
        "títulos con las dos formas sin unir": titulos.str.contains(r"/(?!a\b)") & ~titulos.isin(SIN_UNIR),
        "sin descripción": tabla["descripcion"].str.strip() == "",
        "sin competencias": tabla["competencias"].map(len) == 0,
        "niveles no válidos": ~tabla["nivel"].isin(MINIMOS),
    }
    errores = [f"{nombre}: {sorted(titulos[mal])}" for nombre, mal in filas.items() if mal.any()]

    for nivel, minimo in MINIMOS.items():
        cantidad = (tabla["nivel"] == nivel).sum()
        if cantidad < minimo:
            errores.append(f"solo hay {cantidad} profesiones con nivel {nivel}")

    niveles = dict(zip(titulos, tabla["nivel"], strict=True))
    for nivel, conocidas in ESPERADAS.items():
        for titulo in conocidas:
            if (real := niveles.get(titulo, "no está")) != nivel:
                errores.append(f"{titulo}: se esperaba {nivel} y es: {real}")
    return errores


def main() -> None:
    tabla = pd.read_parquet(ORIGEN)
    print(f"{len(tabla)} profesiones:", tabla["nivel"].value_counts().to_dict())

    if errores := buscar_errores(tabla):
        sys.exit("La tabla no es válida:\n- " + "\n- ".join(errores))
    print(f"Tabla válida. {sum(map(len, ESPERADAS.values()))} profesiones conocidas con el nivel esperado.")


if __name__ == "__main__":
    main()
