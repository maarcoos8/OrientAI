"""Datos que entran y salen de la recomendación de adultos (decisiones 5 y 24)."""

from typing import Annotated, Literal

from pydantic import BaseModel, Field, StringConstraints

Obligatoria = Annotated[str, StringConstraints(strip_whitespace=True, min_length=20, max_length=1000)]
Opcional = Annotated[str, StringConstraints(strip_whitespace=True, max_length=1000)] | None


class Respuestas(BaseModel):
    # La descripción es la pregunta que ve la persona, y también se envía a Gemini.
    experiencia: Obligatoria = Field(
        description="¿Qué trabajos o tareas has hecho, y cuáles disfrutaste más?",
    )
    no_quiero: Obligatoria = Field(
        description="¿Qué es lo que menos te gustó, o qué no querrías hacer en un trabajo?",
    )
    habilidades: Obligatoria = Field(description="¿Qué se te da bien o a qué dedicas tu tiempo libre?")
    entorno: Obligatoria = Field(description="¿Cómo te imaginas tu día a día en el trabajo?")
    condiciones: Opcional = Field(
        None, description="¿Hay algo que debamos tener en cuenta? (horario, esfuerzo físico, carné de conducir…)"
    )
    formacion_previa: Opcional = Field(None, description="¿Tienes algún curso, certificado o carné?")


class Peticion(BaseModel):
    respuestas: Respuestas
    acepta_formacion: bool


class Recomendacion(BaseModel):
    esco_id: str
    titulo: str
    nivel: Literal["directo", "con_fp", "oposicion"]
    explicacion: str


class Resultado(BaseModel):
    resumen: str
    recomendaciones: list[Recomendacion] = Field(min_length=1, description="De mejor a peor encaje")


class TrabajoIdeal(BaseModel):
    """Lo que devuelve Gemini en la llamada 1."""

    trabajo_ideal: str = Field(min_length=1)


class Elegida(BaseModel):
    numero: int
    explicacion: str


class Seleccion(BaseModel):
    """Lo que devuelve Gemini en la llamada 2. Las candidatas van por su número en la lista."""

    # Va primero para que las marque antes de elegir (decisión 21).
    ya_hechas: list[int]
    elegidas: list[Elegida]
    resumen: str = Field(min_length=1)
