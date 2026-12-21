"""Pruebas sin red: Gemini se sustituye por uno simulado."""

import asyncio
import json
from types import SimpleNamespace
from unittest.mock import AsyncMock

import httpx2
import pytest
from fastapi.testclient import TestClient
from google import genai
from google.genai import errors, types

from app.config import limitador
from app.gemini import REINTENTOS
from app.main import app
from app.students.gemini import interpretar
from app.students.schemas import Respuestas
from app.students.scoring import PESOS, calcular_ramas, es_literal

RESPUESTAS = {
    "aficiones": "Me encanta dibujar personajes y hacer cómics con mis amigos.",
    "asignaturas": "Plástica, porque puedo inventar cosas, y lengua.",
    "grupo": "Suelo explicar a los demás lo que no entienden.",
    "no_gusta": "Me aburren las matemáticas y estar haciendo cuentas.",
}
NADA = {"puntuacion": 0, "cita": ""}


def lectura(**leidas: dict) -> str:
    """Respuesta de Gemini con las dimensiones y ramas que se indiquen; el resto, sin mencionar."""
    return json.dumps({
        "riasec": {d: leidas.get(d, NADA) for d in "RIASEC"},
        "ramas": {r: leidas.get(r, NADA) for r in PESOS},
    })


@pytest.fixture
def gemini(monkeypatch) -> AsyncMock:
    """Sin `with TestClient`, la app no arranca de verdad y no hace falta la clave."""
    generar = AsyncMock()
    cliente = SimpleNamespace(aio=SimpleNamespace(models=SimpleNamespace(generate_content=generar)))
    monkeypatch.setattr(app.state, "gemini", cliente, raising=False)
    monkeypatch.setattr(app.state, "config", SimpleNamespace(gemini_modelo="prueba"), raising=False)
    limitador.reset()
    return generar


def pedir(**cambios: str):
    return TestClient(app).post("/api/estudiantes/recomendar", json=RESPUESTAS | cambios)


def test_los_pesos_de_cada_rama_suman_uno():
    for rama, pesos in PESOS.items():
        assert sum(pesos.values()) == pytest.approx(1), rama


def test_calcula_y_ordena_las_ramas():
    ramas = calcular_ramas({"R": 0.2, "I": 0.3, "A": 0.8, "S": 0.9, "E": 0.3, "C": 0.2}, {})
    assert [(r.id, r.afinidad) for r in ramas] == [
        ("social", 78), ("humanidades", 70), ("artes", 68), ("ciencias", 48), ("economia", 26), ("tecnologia", 24),
    ]  # fmt: skip


def test_en_un_empate_va_antes_la_rama_de_la_que_habla():
    ramas = calcular_ramas({"I": 0.9}, {"tecnologia": 0.9})
    assert [(r.id, r.afinidad) for r in ramas[:2]] == [("tecnologia", 69), ("ciencias", 69)]


@pytest.mark.parametrize(("dicho", "afinidad"), [(0, 34), (0.3, 69), (0.6, 69), (0.9, 80)])
def test_hablar_bien_de_una_rama_nunca_la_baja(dicho, afinidad):
    ramas = {r.id: r.afinidad for r in calcular_ramas({"I": 0.9}, {"ciencias": dicho})}
    assert ramas["ciencias"] == afinidad  # sin hablar de ella sería 69


@pytest.mark.parametrize(
    ("cita", "literal"),
    [
        ("dibujar personajes", True),
        ("Dibujar personajes ... puedo inventar cosas", True),
        ("dibujar personajes [...] puedo inventar cosas.", True),
        ("Dibujar personajes. Plástica, porque puedo inventar cosas.", True),
        ("dibujar personajes… arreglar motos", False),  # una frase inventada invalida la cita
        ("Dibujar personajes. Arreglar motos.", False),
        ("pl3stica, porque puedo inventar cosas", True),  # tilde estropeada
        ("pl&aacute;stica, porque puedo inventar cosas", True),
        ("dibujar personajes, plástica", True),
        ("m3sica, porque puedo inventar cosas", False),
        ("123", False),
        ("[...]", False),
        ("", False),
    ],
)
def test_cita_literal(cita, literal):
    assert es_literal(cita, ["me encanta dibujar personajes", "plastica, porque puedo inventar cosas"]) is literal


def test_recomienda_y_descarta_las_citas_inventadas(gemini):
    gemini.return_value.text = lectura(
        A={"puntuacion": 1, "cita": "me encanta dibujar personajes y hacer comics"},  # sin tilde: vale
        R={"puntuacion": 1, "cita": "Me gusta arreglar motos"},  # no lo ha dicho
        I={"puntuacion": 1, "cita": " . "},  # sin cita
        C={"puntuacion": 0, "cita": "Me aburren las matemáticas y estar haciendo cuentas"},  # lo rechaza
    )
    respuesta = pedir()
    assert respuesta.status_code == 200
    ramas = {r["id"]: r["afinidad"] for r in respuesta.json()["ramas"]}
    # Lo que no menciona vale 0.2 y lo que rechaza, 0.
    assert ramas == {"artes": 84, "humanidades": 60, "social": 20, "ciencias": 20, "economia": 12, "tecnologia": 18}
    assert next(iter(ramas)) == "artes"


def test_lo_que_dice_de_una_rama_cuenta_la_mitad(gemini):
    gemini.return_value.text = lectura(
        tecnologia={"puntuacion": 0, "cita": "Me aburren las matemáticas"},
        artes={"puntuacion": 1, "cita": "Me encanta dibujar"},
        ciencias={"puntuacion": 1, "cita": "Me encanta la biología"},  # no lo ha dicho
    )
    ramas = {r["id"]: r["afinidad"] for r in pedir().json()["ramas"]}
    assert ramas == {"artes": 60, "social": 20, "humanidades": 20, "ciencias": 20, "economia": 20, "tecnologia": 10}


def test_sin_ninguna_pista_todo_vale_cero(gemini):
    gemini.return_value.text = lectura(R={"puntuacion": 0.9, "cita": "Me gusta arreglar motos"})
    assert {r["afinidad"] for r in pedir().json()["ramas"]} == {0}


@pytest.mark.parametrize("texto", ["Corta", " " * 30, "a" * 1001])
def test_respuesta_no_valida(gemini, texto):
    assert pedir(aficiones=texto).status_code == 422
    gemini.assert_not_called()


@pytest.mark.parametrize("texto", [None, "", "{", lectura(A={"puntuacion": 7, "cita": "dibujar"})])
def test_respuesta_de_gemini_no_valida(gemini, texto):
    gemini.return_value.text = texto
    assert pedir().status_code == 503


@pytest.mark.parametrize(
    "error", [errors.ServerError(500, {}), errors.ClientError(429, {}), httpx2.ConnectError("sin red"), TimeoutError()]
)
def test_gemini_falla(gemini, error):
    gemini.side_effect = error
    assert pedir().status_code == 503


def test_si_gemini_esta_saturado_se_repite(monkeypatch):
    """Con el cliente de verdad y una red falsa, porque los reintentos los hace la librería de Google."""
    monkeypatch.setattr(REINTENTOS.retry_options, "initial_delay", 0)
    recibidas = []

    def responder(peticion: httpx2.Request) -> httpx2.Response:
        recibidas.append(peticion)
        if len(recibidas) == 1:
            return httpx2.Response(503, json={"error": {"code": 503, "message": "", "status": "UNAVAILABLE"}})
        return httpx2.Response(200, json={"candidates": [{"content": {"parts": [{"text": lectura()}]}}]})

    red = httpx2.AsyncClient(transport=httpx2.MockTransport(responder))
    cliente = genai.Client(api_key="falsa", http_options=types.HttpOptions(httpx_async_client=red))
    asyncio.run(interpretar(cliente, "prueba", Respuestas(**RESPUESTAS)))
    assert len(recibidas) == 2


def test_limite_de_peticiones(gemini):
    gemini.return_value.text = lectura()
    codigos = [pedir().status_code for _ in range(11)]
    assert codigos == [200] * 10 + [429]
