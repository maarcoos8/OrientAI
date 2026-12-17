"""Comprueba que los perfiles de prueba de adultos son válidos y cuadran con el catálogo."""

import json
from pathlib import Path

import pandas as pd
import pytest

from app.adults.search import NIVELES_CON_FORMACION, NIVELES_SIN_FORMACION

DATOS = Path(__file__).resolve().parent.parent / "data"
PERFILES = json.loads((DATOS / "evaluacion" / "perfiles.json").read_text(encoding="utf-8"))

# Contrato de la API de adultos (decisión 5).
OBLIGATORIAS = {"experiencia", "no_quiero", "habilidades", "entorno"}
OPCIONALES = {"condiciones", "formacion_previa"}


@pytest.fixture(scope="module")
def niveles() -> dict[str, str]:
    tabla = pd.read_parquet(DATOS / "processed" / "profesiones.parquet", columns=["titulo", "nivel"])
    return dict(zip(tabla["titulo"], tabla["nivel"], strict=True))


def test_ids_unicos():
    ids = [perfil["id"] for perfil in PERFILES]
    assert len(ids) == len(set(ids))


def test_cada_perfil_tiene_su_trabajo_ideal():
    ideales = json.loads((DATOS / "evaluacion" / "trabajos_ideales.json").read_text(encoding="utf-8"))
    assert ideales.keys() == {perfil["id"] for perfil in PERFILES}
    assert all(ideales.values())


@pytest.mark.parametrize("perfil", PERFILES, ids=lambda perfil: perfil["id"])
def test_peticion_cumple_el_contrato(perfil):
    peticion = perfil["peticion"]
    respuestas = peticion["respuestas"]

    assert peticion.keys() == {"respuestas", "acepta_formacion"}
    assert isinstance(peticion["acepta_formacion"], bool)
    assert OBLIGATORIAS <= respuestas.keys() <= OBLIGATORIAS | OPCIONALES
    for pregunta, texto in respuestas.items():
        minimo = 20 if pregunta in OBLIGATORIAS else 1
        assert minimo <= len(texto) <= 1000, pregunta


@pytest.mark.parametrize("perfil", PERFILES, ids=lambda perfil: perfil["id"])
def test_profesiones_cuadran_con_el_catalogo(perfil, niveles):
    esperadas = [titulo for grupo in perfil["esperadas"].values() for titulo in grupo]
    rechazadas = perfil["rechazadas"]
    permitidos = NIVELES_CON_FORMACION if perfil["peticion"]["acepta_formacion"] else NIVELES_SIN_FORMACION

    assert all(perfil["esperadas"].values()), "hay grupos vacíos"
    assert rechazadas
    assert len(esperadas) == len(set(esperadas)), "una profesión está en dos grupos"
    assert not set(esperadas) & set(rechazadas), "una profesión es esperada y rechazada a la vez"
    assert not {titulo for titulo in esperadas + rechazadas if titulo not in niveles}, "no están en el catálogo"
    assert not {titulo: niveles[titulo] for titulo in esperadas if niveles[titulo] not in permitidos}
