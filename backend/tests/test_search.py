"""Comprueba la búsqueda con vectores inventados, sin llamar a Gemini."""

import numpy as np

from app.adults.search import CANDIDATAS, buscar


def vector(grados: float) -> np.ndarray:
    """Vector de longitud 1: cuanto más cerca están dos ángulos, más se parecen."""
    return np.array([np.cos(np.radians(grados)), np.sin(np.radians(grados))])


CONSULTA = vector(0)


def test_ordena_por_parecido():
    vectores = np.stack([vector(60), vector(10), vector(30)])
    assert buscar(CONSULTA, vectores, ["directo"] * 3, False, lambda_=1) == [1, 2, 0]


def test_filtra_por_nivel():
    niveles = ["requiere_universidad", "con_fp", "directo", "oposicion", "con_experiencia"]
    vectores = np.stack([vector(grados) for grados in range(5)])

    assert buscar(CONSULTA, vectores, niveles, acepta_formacion=False) == [2]
    assert sorted(buscar(CONSULTA, vectores, niveles, acepta_formacion=True)) == [1, 2, 3]


def test_mmr_deja_para_despues_una_variante_casi_igual():
    vectores = np.stack([vector(20), vector(21), vector(-25)])
    niveles = ["directo"] * 3

    assert buscar(CONSULTA, vectores, niveles, False, cuantas=2, lambda_=1) == [0, 1]
    assert buscar(CONSULTA, vectores, niveles, False, cuantas=2) == [0, 2]


def test_devuelve_25_sin_repetir():
    vectores = np.stack([vector(grados) for grados in range(60)])
    filas = buscar(CONSULTA, vectores, ["directo"] * 60, False)
    assert len(filas) == len(set(filas)) == CANDIDATAS


def test_si_hay_menos_profesiones_las_devuelve_todas():
    vectores = np.stack([vector(0), vector(10)])
    assert sorted(buscar(CONSULTA, vectores, ["directo"] * 2, False)) == [0, 1]
    assert buscar(CONSULTA, vectores, ["con_fp"] * 2, False) == []
