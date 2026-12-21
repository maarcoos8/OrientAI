# OrientAI

Web de orientación que ayuda a decidir qué estudiar o a qué dedicarse. Es un proyecto personal de demostración de Francisco y Marcos, no un producto oficial.

- **Qué estudiar:** ordena seis ramas de estudios según lo que cuentas con tus palabras.
- **A qué dedicarme:** recomienda profesiones reales de la base de datos europea ESCO que no piden carrera, y explica por qué encajan.

## Cómo arrancarlo

Hace falta [uv](https://docs.astral.sh/uv/), Node 22.12 o superior, [pnpm](https://pnpm.io/es/) y una clave de [Google AI Studio](https://aistudio.google.com/apikey).

**API**, desde `backend/`:

1. Copia `.env.example` como `.env` y pon tu clave en `GEMINI_API_KEY`.
2. Ejecuta:

```
uv sync
uv run uvicorn app.main:app --reload
```

**Web**, desde `frontend/` y en otra terminal:

```
pnpm install
pnpm dev
```

La web se abre en http://localhost:5173 y la documentación de la API, en http://localhost:8000/docs.

## Tests

| Desde | Comando | Qué prueba |
|---|---|---|
| `backend/` | `uv run pytest` | La API, sin llamar a Gemini |
| `backend/` | `uv run pytest -m gemini` | Las respuestas de ejemplo de estudiantes, con Gemini de verdad (gasta cuota) |
| `frontend/` | `pnpm test` | El cuestionario en el navegador, sin backend (necesita Chrome) |

## Despliegue

La web y la API se publican juntas en [Vercel](https://vercel.com/docs/services), en un solo proyecto configurado en `vercel.json`: `/api` va al backend y el resto, a la web. La clave se pone en la variable de entorno `GEMINI_API_KEY` del proyecto. Cada push a `main` publica una versión nueva.

## Documentación

- [Qué es el proyecto](docs/project.md)
- [Decisiones técnicas](docs/decisions.md)
- [Maquetas y sistema de diseño](frontend/design/README.md)
