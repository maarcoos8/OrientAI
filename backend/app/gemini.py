"""Lo común a las llamadas a Gemini de los dos itinerarios: los reintentos y los fallos."""

import logging
from collections.abc import Iterator
from contextlib import contextmanager

import httpx2
from google.genai import errors, types

logger = logging.getLogger(__name__)

# Gemini se satura a menudo (error 503): se repite hasta 2 veces más, con 1 s de espera (decisión 24).
REINTENTOS = types.HttpOptions(
    retry_options=types.HttpRetryOptions(attempts=3, initial_delay=1, exp_base=1, jitter=0, http_status_codes=[503])
)


class GeminiNoDisponible(Exception):
    """Gemini falla, tarda demasiado o responde algo que no se puede usar."""


@contextmanager
def fallos_de_gemini() -> Iterator[None]:
    """Convierte cualquier fallo de una llamada a Gemini en GeminiNoDisponible."""
    try:
        yield
    except (errors.APIError, httpx2.HTTPError, TimeoutError, ValueError) as error:
        # Solo el tipo: el mensaje de validación incluiría lo que ha escrito la persona.
        logger.warning("Gemini ha fallado: %s", error if isinstance(error, errors.APIError) else type(error).__name__)
        raise GeminiNoDisponible from None
