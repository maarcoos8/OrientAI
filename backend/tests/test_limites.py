"""Límites por IP de los dos itinerarios (decisión 25), sin llegar a llamar a Gemini."""

import time
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient
from test_adults import RESPUESTAS as ADULTO
from test_students import RESPUESTAS as ESTUDIANTE

from app.adults import router as adultos
from app.config import limitador
from app.gemini import GeminiNoDisponible
from app.main import app
from app.students import router as estudiantes

ITINERARIOS = [
    ("/api/adultos/recomendar", {"respuestas": ADULTO, "acepta_formacion": True}, 5),
    ("/api/estudiantes/recomendar", ESTUDIANTE, 10),
]


@pytest.fixture(autouse=True)
def reloj(monkeypatch):
    """Un reloj que se adelanta a mano. Gemini falla siempre: un 503 es una petición que ha pasado el límite."""

    async def fallar(*_):
        raise GeminiNoDisponible

    monkeypatch.setattr(adultos, "recomendar", fallar)
    monkeypatch.setattr(estudiantes, "interpretar", fallar)
    estado = {"gemini": None, "catalogo": None, "config": SimpleNamespace(gemini_modelo="prueba")}
    for nombre, valor in estado.items():
        monkeypatch.setattr(app.state, nombre, valor, raising=False)
    limitador.reset()
    ahora = SimpleNamespace(segundos=time.time())
    monkeypatch.setattr(time, "time", lambda: ahora.segundos)
    yield ahora
    limitador.reset()


def pedir(ruta: str, cuerpo: dict, ip: str = "1.1.1.1"):
    return TestClient(app).post(ruta, json=cuerpo, headers={"x-forwarded-for": ip})


@pytest.mark.parametrize(("ruta", "cuerpo", "por_minuto"), ITINERARIOS)
def test_limite_por_minuto_y_por_dia(reloj, ruta, cuerpo, por_minuto):
    aceptadas = 0
    while aceptadas < 20:
        assert [pedir(ruta, cuerpo).status_code for _ in range(por_minuto)] == [503] * por_minuto
        aceptadas += por_minuto
        if aceptadas < 20:
            # Las que frena el límite por minuto no gastan del diario.
            assert pedir(ruta, cuerpo).json() == {"detail": "limite_por_minuto"}
        reloj.segundos += 61
    respuesta = pedir(ruta, cuerpo)
    assert (respuesta.status_code, respuesta.json()) == (429, {"detail": "limite_diario"})

    assert pedir(ruta, cuerpo, ip="2.2.2.2").status_code == 503  # otra persona no se ve afectada
    reloj.segundos += 24 * 60 * 60
    assert pedir(ruta, cuerpo).status_code == 503
