"""Respuestas de ejemplo contra Gemini de verdad:  uv run pytest -m gemini"""

import pytest
from fastapi.testclient import TestClient

from app.config import limitador
from app.main import app

pytestmark = pytest.mark.gemini

# Rama esperada y respuestas: aficiones, asignaturas, grupo y no_gusta.
CASOS = [
    (
        "social",
        "Cuidar de mis primos pequeños y quedar con mis amigas a hablar de sus problemas.",
        "Me gusta tutoría y valores, porque hablamos de cómo se siente la gente.",
        "Me ocupo de que nadie se quede fuera y ayudo al que va más perdido.",
        "Estar sola delante de un ordenador toda la tarde, se me hace eterno.",
    ),
    (
        "artes",
        "Dibujando en la tablet y editando vídeos, se me van las horas.",
        "Plástica y dibujo técnico, porque puedo diseñar cosas mías desde cero.",
        "Hago la portada, los dibujos y que la presentación quede bonita.",
        "Los ejercicios repetitivos de mates y memorizar fechas.",
    ),
    (
        "humanidades",
        "Leyendo novelas y escribiendo relatos, y viendo documentales de historia.",
        "Lengua, historia y filosofía: me gusta debatir y entender por qué pensamos así.",
        "Redacto el trabajo y explico a los demás las partes difíciles del tema.",
        "La tecnología y montar cosas, nunca me sale nada.",
    ),
    (
        "ciencias",
        "Viendo vídeos de biología y de cómo funciona el cuerpo humano y las enfermedades.",
        "Biología y química, porque quiero saber por qué pasan las cosas y cómo se curan.",
        "Busco la información, compruebo que sea verdad y ayudo a quien no lo entiende.",
        "Vender cosas o tener que convencer a la gente.",
    ),
    (
        "economia",
        "Revendo zapatillas por internet y miro cuánto gano con cada una.",
        "Economía, porque me gustaría montar mi propio negocio algún día.",
        "Siempre acabo de líder: reparto las tareas, apunto los plazos y controlo el dinero.",
        "Dibujar y las clases de plástica, no tengo paciencia.",
    ),
    (
        "tecnologia",
        "Montando ordenadores por piezas y programando un robot con Arduino.",
        "Tecnología y mates, porque me gusta resolver problemas y que las cosas funcionen.",
        "Hago la parte técnica: monto la maqueta y arreglo lo que falla.",
        "Escribir redacciones largas y hablar en público.",
    ),
    (
        # Un oficio manual, con faltas y sin tildes.
        "tecnologia",
        "arreglando la moto con mi padre y desmontando motores para ver como van por dentro",
        "tecnologia xq es la unica donde usamos herramientas y hacemos cosas de verdad",
        "de construir lo q haya q hacer y de buscar xq no funciona algo",
        "estar sentado estudiando de memoria y los trabajos de escribir",
    ),
    (
        # Lo que rechaza aparece con mucho detalle: no debe contar a favor.
        "artes",
        "Tocando la guitarra y componiendo canciones en mi cuarto.",
        "Música y plástica, son las únicas en las que puedo crear algo mío.",
        "Pongo las ideas creativas y hago los dibujos del mural.",
        "Programar, montar circuitos, resolver problemas de física y cualquier cosa de ordenadores.",
    ),
    (
        # Caso real: salía Artes y Humanidades por encima de Tecnología.
        "tecnologia",
        "jugando a videojuegos",
        "siempre me han gustado mucho las matemáticas porque se me daban bien, me llama la atención la tecnología y los "
        "ordenadores",
        "me gusta que la parte visual se vea bonita, no me gusta presentar un trabajo feo",
        "lo que menos me gusta es estudiar historia. me aburre también la filosofía",
    ),
    (
        "tecnologia",
        "Jugando a videojuegos y trasteando con el ordenador.",
        "Tecnología e informática, me gustan los ordenadores.",
        "Suelo hacer la presentación en el ordenador y buscar cosas.",
        "Historia y filosofía, me aburren muchísimo.",
    ),
    (
        "tecnologia",
        "Los videojuegos, la tecnología y los ordenadores.",
        "Tecnología, porque me gustan los ordenadores.",
        "Me encargo de la parte del ordenador y de explicar el trabajo.",
        "Historia y filosofía, son un rollo.",
    ),
    (
        "tecnologia",
        "Juego a videojuegos con mis amigos casi todos los días.",
        "Informática porque me gusta la tecnología y los videojuegos.",
        "De las ideas y de que la presentación quede bien.",
        "Me aburren la historia y la filosofía.",
    ),
    (
        # Un adulto que quiere volver a estudiar.
        "ciencias",
        "Cuando mis hijos me dejan un rato, leo sobre nutrición y sobre cómo funcionan las enfermedades.",
        "Hace veinte años que dejé los estudios, pero la biología y la química me encantaban.",
        "En el trabajo soy la que busca los datos y comprueba que todo esté bien.",
        "Vender y estar pendiente de las cuentas de la tienda.",
    ),
]


@pytest.fixture(scope="module")
def api():
    limitador.enabled = False
    with TestClient(app) as cliente:
        yield cliente
    limitador.enabled = True


@pytest.mark.parametrize(("esperada", "aficiones", "asignaturas", "grupo", "no_gusta"), CASOS)
def test_rama_esperada(api, esperada, aficiones, asignaturas, grupo, no_gusta):
    respuesta = api.post(
        "/api/estudiantes/recomendar",
        json={"aficiones": aficiones, "asignaturas": asignaturas, "grupo": grupo, "no_gusta": no_gusta},
    )
    assert respuesta.status_code == 200, respuesta.text
    ramas = respuesta.json()["ramas"]
    assert ramas[0]["id"] == esperada, ramas
