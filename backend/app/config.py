from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from slowapi import Limiter
from slowapi.util import get_remote_address


class Config(BaseSettings):
    """Se lee de las variables de entorno o de backend/.env (ver .env.example)."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    gemini_api_key: SecretStr
    gemini_modelo: str = "gemini-3.5-flash-lite"


# shortcut: cuenta las peticiones en memoria, cambiar si hay más de un proceso o un proxy delante.
limitador = Limiter(key_func=get_remote_address)
