"""Comprueba que los perfiles de prueba de adultos son válidos y cuadran con el catálogo."""

import json
from pathlib import Path

import pandas as pd
import pytest

from app.adults.schemas import Peticion
from app.adults.search import NIVELES_CON_FORMACION, NIVELES_SIN_FORMACION

DATOS = Path(__file__).resolve().parent.parent / "data"
PERFILES = json.loads((DATOS / "evaluacion" / "perfiles.json").read_text(encoding="utf-8"))
VARIANTES = json.loads((DATOS / "evaluacion" / "variantes.json").read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def niveles() -> dict[str, str]:
    tabla = pd.read_parquet(DATOS / "processed" / "profesiones.parquet", columns=["titulo", "nivel"])
    return dict(zip(tabla["titulo"], tabla["nivel"], strict=True))


def test_ids_unicos():
    ids = [perfil["id"] for perfil in PERFILES + VARIANTES]
    assert len(ids) == len(set(ids))


def test_cada_variante_tiene_su_base_y_cada_hombre_su_mujer():
    bases = {perfil["id"]: perfil["peticion"]["acepta_formacion"] for perfil in PERFILES}
    por_tipo = {tipo: {v["base"] for v in VARIANTES if v["tipo"] == tipo} for tipo in ("parafrasis", "hombre", "mujer")}
    assert {v["tipo"] for v in VARIANTES} == por_tipo.keys()
    assert por_tipo["hombre"] == por_tipo["mujer"]
    # Si cambiara acepta_formacion, cambiarían también las profesiones permitidas.
    assert all(variante["peticion"]["acepta_formacion"] == bases[variante["base"]] for variante in VARIANTES)


def test_cada_perfil_tiene_su_trabajo_ideal():
    ideales = json.loads((DATOS / "evaluacion" / "trabajos_ideales.json").read_text(encoding="utf-8"))
    assert ideales.keys() == {perfil["id"] for perfil in PERFILES}
    assert all(ideales.values())


@pytest.mark.parametrize("perfil", PERFILES + VARIANTES, ids=lambda perfil: perfil["id"])
def test_peticion_cumple_el_contrato(perfil):
    # strict y la comparación: ni un campo de más ni un valor convertido sin querer.
    peticion = Peticion.model_validate(perfil["peticion"], strict=True)
    assert peticion.model_dump(exclude_unset=True) == perfil["peticion"]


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
