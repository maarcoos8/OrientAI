"""Búsqueda de las profesiones que encajan con una consulta, sin IA generativa (decisiones 9, 10 y 23)."""

from collections.abc import Sequence

import numpy as np

CANDIDATAS = 25
LAMBDA = 0.9  # 1: solo cuenta el encaje con la persona. Cuanto más baja, más variedad se fuerza.

# El resto de niveles no se recomienda nunca (decisiones 3 y 21).
NIVELES_SIN_FORMACION = frozenset({"directo"})
NIVELES_CON_FORMACION = NIVELES_SIN_FORMACION | {"con_fp", "oposicion"}


def buscar(
    consulta: np.ndarray,
    vectores: np.ndarray,
    niveles: Sequence[str],
    acepta_formacion: bool,
    cuantas: int = CANDIDATAS,
    lambda_: float = LAMBDA,
) -> list[int]:
    """Filas de `vectores` elegidas, de la primera a la última. `niveles` tiene el nivel de cada fila.

    Los vectores tienen longitud 1, así que el producto escalar es la similitud coseno.
    """
    permitidos = NIVELES_CON_FORMACION if acepta_formacion else NIVELES_SIN_FORMACION
    filas = np.flatnonzero([nivel in permitidos for nivel in niveles])
    posibles = vectores[filas]
    encaje = posibles @ consulta

    # MMR: se eligen una a una, restando puntos a las que se parecen mucho a alguna ya elegida.
    repeticion = np.zeros(len(filas))
    elegidas: list[int] = []
    for _ in range(min(cuantas, len(filas))):
        puntos = lambda_ * encaje - (1 - lambda_) * repeticion
        puntos[elegidas] = -np.inf
        mejor = int(puntos.argmax())
        elegidas.append(mejor)
        repeticion = np.maximum(repeticion, posibles @ posibles[mejor])
    return filas[elegidas].tolist()
