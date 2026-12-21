from fastapi import Request
from fastapi.responses import JSONResponse
from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from slowapi import Limiter
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address


class Config(BaseSettings):
    """Se lee de las variables de entorno o de backend/.env (ver .env.example)."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    gemini_api_key: SecretStr
    gemini_modelo: str = "gemini-3.5-flash-lite"


def leer_ip(request: Request) -> str:
    """En Vercel, la IP del visitante llega en x-forwarded-for, y no se puede falsear porque Vercel la sobrescribe."""
    return request.headers.get("x-forwarded-for", "").split(",")[0].strip() or get_remote_address(request)


# shortcut: cuenta en memoria, así que se pierde si el backend se reinicia. Si no basta, Redis (decisión 25).
limitador = Limiter(key_func=leer_ip)


def limite_superado(request: Request, error: RateLimitExceeded) -> JSONResponse:
    """Dice qué límite se ha superado, porque la web muestra un mensaje distinto para cada uno."""
    diario = error.limit.limit.GRANULARITY.name == "day"
    return JSONResponse({"detail": "limite_diario" if diario else "limite_por_minuto"}, status_code=429)
