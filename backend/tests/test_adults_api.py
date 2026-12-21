"""Comprueba que POST /api/adultos/recomendar cumple el contrato (decisión 5), con un Gemini falso."""

from dataclasses import replace
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient
from google.genai import errors
from test_adults import CATALOGO, IDEAL, RESPUESTAS, GeminiFalso, seleccion

from app.adults import recommend
from app.adults.catalog import Catalogo
from app.config import limitador
from app.main import app

ELEGIDAS = seleccion(2, 1).model_dump_json()
NINGUNA = seleccion(99).model_dump_json()


@pytest.fixture(autouse=True)
def estado(monkeypatch):
    """Sin `with TestClient`, la app no arranca de verdad y no hace falta la clave."""
    monkeypatch.setattr(app.state, "config", SimpleNamespace(gemini_modelo="prueba"), raising=False)
    limitador.reset()


@pytest.fixture
def usar(monkeypatch):
    """Pone el Gemini falso que se indique y, si hace falta, otro catálogo."""

    def poner(cliente: GeminiFalso, catalogo: Catalogo = CATALOGO) -> GeminiFalso:
        monkeypatch.setattr(app.state, "gemini", cliente, raising=False)
        monkeypatch.setattr(app.state, "catalogo", catalogo, raising=False)
        return cliente

    return poner


def pedir(respuestas: dict = RESPUESTAS, **resto):
    return TestClient(app).post("/api/adultos/recomendar", json={"respuestas": respuestas, **resto})


def test_devuelve_lo_que_dice_el_contrato(usar):
    usar(GeminiFalso(IDEAL, ELEGIDAS))
    respuesta = pedir(acepta_formacion=True)
    assert respuesta.status_code == 200
    assert respuesta.json() == {
        "resumen": "Te gusta arreglar cosas.",
        "recomendaciones": [
            {"esco_id": "id-2", "titulo": "Profesión 2", "nivel": "directo", "explicacion": "Por 2"},
            {"esco_id": "id-1", "titulo": "Profesión 1", "nivel": "directo", "explicacion": "Por 1"},
        ],
    }


@pytest.mark.parametrize(("acepta", "niveles"), [(True, {"directo", "con_fp"}), (False, {"directo"})])
def test_solo_propone_formacion_a_quien_la_acepta(usar, acepta, niveles):
    profesiones = [replace(p, nivel="con_fp" if n % 2 else "directo") for n, p in enumerate(CATALOGO.profesiones)]
    catalogo = replace(CATALOGO, profesiones=profesiones, niveles=[p.nivel for p in profesiones])
    cliente = usar(GeminiFalso(IDEAL, ELEGIDAS), catalogo)
    assert pedir(acepta_formacion=acepta).status_code == 200
    assert {candidata["nivel"] for candidata in cliente.enviado[1]["candidatas"]} == niveles


@pytest.mark.parametrize(
    ("respuestas", "resto"),
    [
        (RESPUESTAS | {"experiencia": "Corta"}, {"acepta_formacion": True}),
        ({n: t for n, t in RESPUESTAS.items() if n != "entorno"}, {"acepta_formacion": True}),
        (RESPUESTAS, {}),
    ],
    ids=["corta", "falta una obligatoria", "falta acepta_formacion"],
)
def test_peticion_no_valida(usar, respuestas, resto):
    cliente = usar(GeminiFalso())
    assert pedir(respuestas, **resto).status_code == 422
    assert not cliente.enviado


def test_gemini_falla(monkeypatch, usar):
    async def fallar(**_):
        raise errors.ServerError(503, {})

    cliente = usar(GeminiFalso())
    monkeypatch.setattr(cliente, "generate_content", fallar)
    assert pedir(acepta_formacion=True).status_code == 503


def test_gemini_tarda_demasiado(monkeypatch, usar):
    monkeypatch.setattr(recommend, "SEGUNDOS_MAXIMOS", 0.01)
    usar(GeminiFalso(IDEAL, espera=1))
    assert pedir(acepta_formacion=True).status_code == 503


def test_ninguna_profesion_valida(usar):
    cliente = usar(GeminiFalso(IDEAL, NINGUNA, NINGUNA))
    assert pedir(acepta_formacion=True).status_code == 503
    assert len(cliente.enviado) == 3  # la segunda llamada se ha repetido


def test_limite_de_peticiones(usar):
    usar(GeminiFalso(*[IDEAL, ELEGIDAS] * 5))
    codigos = [pedir(acepta_formacion=True).status_code for _ in range(6)]
    assert codigos == [200] * 5 + [429]
