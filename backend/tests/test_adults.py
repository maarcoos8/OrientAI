"""Comprueba el recorrido de adultos con un Gemini falso, sin gastar llamadas."""

import asyncio
import json
from dataclasses import replace
from types import SimpleNamespace

import httpx2
import numpy as np
import pytest
from google import genai
from google.genai import types
from pydantic import ValidationError

from app.adults import recommend
from app.adults.catalog import Catalogo, Profesion, cargar_catalogo
from app.adults.embeddings import DIMENSIONES
from app.adults.gemini import describir_trabajo_ideal
from app.adults.recommend import MAX_RECOMENDACIONES, comprobar, recomendar
from app.adults.schemas import Elegida, Peticion, Seleccion
from app.gemini import REINTENTOS, GeminiNoDisponible

CANDIDATAS = [
    # Cada una de una familia distinta, para que el límite por familia no las quite.
    Profesion(f"id-{n}", f"Profesión {n}", [], "Descripción", ["competencia"], "directo", isco=f"{n:03}1")
    for n in range(1, 11)
]
CATALOGO = Catalogo(CANDIDATAS, np.eye(len(CANDIDATAS), DIMENSIONES, dtype=np.float32), ["directo"] * len(CANDIDATAS))
RESPUESTAS = {
    "experiencia": "He trabajado en un almacén y me gustó.",
    "no_quiero": "Estar sentado en una oficina todo el día.",
    "habilidades": "Se me da bien arreglar cosas en casa.",
    "entorno": "En un taller pequeño, con poca gente.",
    "condiciones": "No puedo trabajar de noche.",
}
PETICION = Peticion.model_validate({"respuestas": RESPUESTAS, "acepta_formacion": False})


def seleccion(*numeros: int, ya_hechas: tuple[int, ...] = (), chocan: tuple[int, ...] = ()) -> Seleccion:
    elegidas = [
        Elegida(numero=numero, como_es="De día", choca=numero in chocan, explicacion=f"Por {numero}")
        for numero in numeros
    ]
    return Seleccion(ya_hechas=list(ya_hechas), elegidas=elegidas, resumen="Te gusta arreglar cosas.")


class GeminiFalso:
    """Devuelve los textos dados, en orden, y guarda lo que se le envía."""

    def __init__(self, *textos: str, espera: float = 0):
        self.textos = list(textos)
        self.espera = espera
        self.enviado: list[dict] = []
        self.aio = SimpleNamespace(models=self)

    async def generate_content(self, *, contents, **_):
        await asyncio.sleep(self.espera)
        self.enviado.append(json.loads(contents))
        return SimpleNamespace(text=self.textos.pop(0))

    async def embed_content(self, **_):
        return SimpleNamespace(embeddings=[SimpleNamespace(values=[1.0] * DIMENSIONES)])


IDEAL = json.dumps({"trabajo_ideal": "Repara objetos en un taller."})


def ejecutar(cliente: GeminiFalso):
    return asyncio.run(recomendar(cliente, "modelo", CATALOGO, PETICION))


def test_comprobar_respeta_el_orden_y_usa_los_datos_del_catalogo():
    elegidas = comprobar(seleccion(3, 1), CANDIDATAS)
    assert [(r.esco_id, r.titulo, r.explicacion) for r in elegidas] == [
        ("id-3", "Profesión 3", "Por 3"),
        ("id-1", "Profesión 1", "Por 1"),
    ]


def test_comprobar_quita_inventadas_repetidas_y_ya_hechas():
    elegidas = comprobar(seleccion(0, -1, 11, 2, 2, 5, 4, ya_hechas=(5,)), CANDIDATAS)
    assert [r.esco_id for r in elegidas] == ["id-2", "id-4"]


def test_comprobar_quita_las_que_chocan():
    elegidas = comprobar(seleccion(3, 1, 2, ya_hechas=(1,), chocan=(3,)), CANDIDATAS)
    assert [r.esco_id for r in elegidas] == ["id-2"]


def test_comprobar_deja_8_como_maximo():
    assert len(comprobar(seleccion(*range(1, 11)), CANDIDATAS)) == MAX_RECOMENDACIONES


def test_comprobar_limita_las_de_la_misma_familia_y_usa_las_reservas():
    # La 1, la 2 y la 3 son de la familia 821 aunque cambie la cuarta cifra.
    candidatas = [replace(p, isco=f"821{n}") if n < 3 else p for n, p in enumerate(CANDIDATAS)]
    elegidas = comprobar(seleccion(1, 2, 3, 4, 5), candidatas, max_por_familia=2)
    assert [r.esco_id for r in elegidas] == ["id-1", "id-2", "id-4", "id-5"]


def test_recorrido_completo():
    cliente = GeminiFalso(IDEAL, seleccion(2, 1).model_dump_json())
    resultado = ejecutar(cliente)

    assert len(resultado.recomendaciones) == 2
    assert resultado.resumen == "Te gusta arreglar cosas."
    # Las condiciones no sirven para buscar, solo para descartar (decisión 6).
    primera, segunda = cliente.enviado
    assert RESPUESTAS["condiciones"] not in primera.values()
    assert RESPUESTAS["condiciones"] in segunda["respuestas"].values()
    assert [candidata["numero"] for candidata in segunda["candidatas"]] == list(range(1, 11))


def test_si_no_queda_ninguna_repite_solo_la_segunda_llamada():
    cliente = GeminiFalso(IDEAL, seleccion(99).model_dump_json(), seleccion(1).model_dump_json())
    assert len(ejecutar(cliente).recomendaciones) == 1
    assert len(cliente.enviado) == 3


def test_si_vuelve_a_no_quedar_ninguna_falla():
    vacia = seleccion(1, ya_hechas=(1,)).model_dump_json()
    with pytest.raises(GeminiNoDisponible):
        ejecutar(GeminiFalso(IDEAL, vacia, vacia))


def test_una_respuesta_que_no_es_json_falla():
    with pytest.raises(GeminiNoDisponible):
        ejecutar(GeminiFalso('{"trabajo_ideal": "cort'))


def test_falla_si_tarda_demasiado(monkeypatch):
    monkeypatch.setattr(recommend, "SEGUNDOS_MAXIMOS", 0.01)
    with pytest.raises(GeminiNoDisponible):
        ejecutar(GeminiFalso(IDEAL, espera=1))


@pytest.mark.parametrize(("codigo", "fallos", "peticiones"), [(503, 2, 3), (503, 3, 3), (400, 1, 1)])
def test_solo_se_reintenta_si_gemini_esta_saturado(monkeypatch, codigo, fallos, peticiones):
    """Con el cliente de verdad y una red falsa, porque los reintentos los hace la librería de Google."""
    monkeypatch.setattr(REINTENTOS.retry_options, "initial_delay", 0)
    recibidas = []

    def responder(peticion: httpx2.Request) -> httpx2.Response:
        recibidas.append(peticion)
        if len(recibidas) <= fallos:
            return httpx2.Response(codigo, json={"error": {"code": codigo, "message": "", "status": "ERROR"}})
        return httpx2.Response(200, json={"candidates": [{"content": {"parts": [{"text": IDEAL}]}}]})

    red = httpx2.AsyncClient(transport=httpx2.MockTransport(responder))
    cliente = genai.Client(api_key="falsa", http_options=types.HttpOptions(httpx_async_client=red))
    llamada = describir_trabajo_ideal(cliente, "modelo", PETICION.respuestas)
    if fallos < peticiones:
        assert asyncio.run(llamada) == "Repara objetos en un taller."
    else:
        with pytest.raises(GeminiNoDisponible):
            asyncio.run(llamada)
    assert len(recibidas) == peticiones


@pytest.mark.parametrize(
    "cambio", [{"experiencia": "corta"}, {"experiencia": " " * 30}, {"entorno": None}, {"condiciones": "a" * 1001}]
)
def test_la_peticion_valida_las_respuestas(cambio):
    with pytest.raises(ValidationError):
        Peticion.model_validate({"respuestas": RESPUESTAS | cambio, "acepta_formacion": True})


def test_las_opcionales_se_pueden_omitir_o_ser_cortas():
    sin_condiciones = {nombre: texto for nombre, texto in RESPUESTAS.items() if nombre != "condiciones"}
    respuestas = sin_condiciones | {"formacion_previa": "Carné B"}
    assert Peticion.model_validate({"respuestas": respuestas, "acepta_formacion": True}).respuestas.condiciones is None


def test_el_catalogo_cuadra_con_los_vectores():
    catalogo = cargar_catalogo()
    assert len(catalogo.profesiones) == len(catalogo.vectores) == len(catalogo.niveles)
    assert [profesion.nivel for profesion in catalogo.profesiones] == catalogo.niveles
