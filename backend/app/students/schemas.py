"""Datos que entran y salen de la recomendación de estudiantes (decisión 17)."""

from typing import Annotated, Literal

from pydantic import BaseModel, Field, StringConstraints

Rama = Literal["social", "artes", "humanidades", "ciencias", "economia", "tecnologia"]

Respuesta = Annotated[str, StringConstraints(strip_whitespace=True, min_length=20, max_length=1000)]


class Respuestas(BaseModel):
    # La descripción es la pregunta que ve el estudiante, y también se envía a Gemini.
    aficiones: Respuesta = Field(description="¿En qué cosas se te pasa el tiempo volando?")
    asignaturas: Respuesta = Field(description="¿Qué asignaturas o temas te gustan más, y por qué?")
    grupo: Respuesta = Field(description="Cuando haces un trabajo en grupo, ¿qué parte prefieres hacer tú?")
    no_gusta: Respuesta = Field(description="¿Qué es lo que más te aburre o menos te gusta hacer?")


class Afinidad(BaseModel):
    id: Rama
    afinidad: int = Field(ge=0, le=100, description="Porcentaje de afinidad")


class Recomendacion(BaseModel):
    ramas: list[Afinidad] = Field(description="Las seis ramas, de más a menos afín")


class Puntuacion(BaseModel):
    # La cita va primero para que Gemini puntúe a partir de ella.
    cita: str
    puntuacion: float = Field(ge=0, le=1)


class LecturaRiasec(BaseModel):
    R: Puntuacion
    I: Puntuacion  # noqa: E741
    A: Puntuacion
    S: Puntuacion
    E: Puntuacion
    C: Puntuacion


class LecturaRamas(BaseModel):
    social: Puntuacion
    artes: Puntuacion
    humanidades: Puntuacion
    ciencias: Puntuacion
    economia: Puntuacion
    tecnologia: Puntuacion


class Lectura(BaseModel):
    """Lo que Gemini interpreta: cómo es el estudiante y qué dice expresamente de cada rama."""

    riasec: LecturaRiasec
    ramas: LecturaRamas
