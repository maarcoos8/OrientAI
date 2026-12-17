"""De la lectura de Gemini a las ramas ordenadas. Solo cálculo: no conoce ni la API ni Gemini."""

import html
import re
import unicodedata

from app.students.schemas import Afinidad, Lectura, LecturaRamas, LecturaRiasec, Rama, Respuestas

# Cuánto pesa cada dimensión RIASEC en cada rama. Es una estimación nuestra; cada fila suma 1.
PESOS: dict[Rama, dict[str, float]] = {
    "social": {"S": 0.8, "E": 0.2},
    "artes": {"A": 0.8, "R": 0.2},
    "humanidades": {"A": 0.5, "S": 0.25, "I": 0.25},
    "ciencias": {"I": 0.7, "S": 0.3},
    "economia": {"E": 0.6, "C": 0.4},
    "tecnologia": {"R": 0.5, "I": 0.4, "C": 0.1},
}

# Lo que el estudiante no menciona. No es 0 porque el 0 es para lo que rechaza.
SIN_PISTAS = 0.2

# Desde aquí, lo que dice de una rama es a favor ("lo menciona de pasada" en la escala de Gemini).
A_FAVOR = 0.3


def normalizar(texto: str) -> str:
    """Sin tildes, mayúsculas ni espacios de más: Gemini a veces los corrige al citar."""
    sin_tildes = "".join(c for c in unicodedata.normalize("NFKD", texto) if not unicodedata.combining(c))
    return " ".join(sin_tildes.casefold().split()).strip(" .,;:\"'«»“”")


def es_literal(cita: str, textos: list[str]) -> bool:
    """Si todo lo citado está en las respuestas.

    Va trozo a trozo porque Gemini a veces une frases de varias respuestas, con comas, puntos o "[...]".
    También estropea a veces las tildes ("atenci&oacute;n", "atenci3n"): lo que no es una letra vale por cualquiera.
    """
    trozos = [normalizar(trozo) for trozo in re.split(r"[.,…\[\]]", html.unescape(cita))]
    patrones = [re.sub("[^a-z ]", ".", trozo) for trozo in trozos if re.search("[a-z]", trozo)]
    return bool(patrones) and all(any(re.search(patron, texto) for texto in textos) for patron in patrones)


def puntuaciones_con_cita(lectura: LecturaRiasec | LecturaRamas, respuestas: Respuestas) -> dict[str, float]:
    """Solo las puntuaciones cuya cita está en las respuestas: el resto no lo ha dicho el estudiante."""
    textos = [normalizar(texto) for texto in respuestas.model_dump().values()]
    return {nombre: leida.puntuacion for nombre, leida in lectura if es_literal(leida.cita, textos)}


def calcular_ramas(riasec: dict[str, float], directas: dict[str, float]) -> list[Afinidad]:
    """Ramas de más a menos afín.

    La afinidad sale del perfil RIASEC y, si el estudiante habla de esa rama, es la media con lo que dice de ella.
    Si habla bien, la media solo puede subirla: contar que algo te gusta nunca debe restar.
    RIASEC no distingue materias: sin esto, "me aburre la historia" no bajaría Humanidades.
    """
    # Si nada muestra interés, todo vale 0: no hay con qué recomendar.
    sin_mencionar = SIN_PISTAS if any(riasec.values()) or any(directas.values()) else 0.0
    ramas = []
    for rama, pesos in PESOS.items():
        afinidad = sum(peso * riasec.get(dimension, sin_mencionar) for dimension, peso in pesos.items())
        if rama in directas:
            media = (afinidad + directas[rama]) / 2
            afinidad = max(afinidad, media) if directas[rama] >= A_FAVOR else media
        ramas.append(Afinidad(id=rama, afinidad=round(100 * afinidad)))
    # En un empate va antes la rama de la que habla mejor.
    return sorted(ramas, key=lambda rama: (rama.afinidad, directas.get(rama.id, 0)), reverse=True)


def recomendar_ramas(lectura: Lectura, respuestas: Respuestas) -> list[Afinidad]:
    return calcular_ramas(
        puntuaciones_con_cita(lectura.riasec, respuestas), puntuaciones_con_cita(lectura.ramas, respuestas)
    )
