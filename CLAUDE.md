# OrientAI

OrientAI es una web de orientación que ayuda a decidir qué estudiar o a qué dedicarse. Es un proyecto personal de demostración (nació en un hackatón), no un producto oficial ni de cara al público.

Tiene dos itinerarios:

- **Estudiantes** (ESO y Bachillerato): recomienda hacia qué rama de estudios enfocar su camino (por ejemplo, social, artes, ciencias o tecnología), con su afinidad para cada una. El estudiante puede responder con sus palabras o con un test de respuestas cerradas, y las dos opciones dan el mismo tipo de resultado.
- **Adultos** sin estudios superiores: recomienda profesiones reales de la base de datos europea ESCO y explica por qué encajan.

## Reparto del trabajo

| Persona | Se encarga de |
|---|---|
| Francisco | El frontend y la parte de estudiantes (el sistema de recomendación de estudios) |
| Marcos | El backend y el RAG de empleo del itinerario de adultos |

Cada uno toma las decisiones técnicas de su parte. Lo que afecta a las dos partes (por ejemplo, el contrato de la API entre frontend y backend) se acuerda entre los dos.

## Stack

- **Frontend:** React + TypeScript + Vite, con Tailwind CSS para los estilos.
  - Los colores, sombras y demás valores del sistema de diseño se definen una sola vez como tokens en `@theme` y se usan como clases; no escribas valores sueltos a mano.
  - La interfaz se organiza por componentes: lo que se repite (botones, tarjetas, preguntas…) va en su propio componente en lugar de copiar las clases de Tailwind.
- **Backend:** Python con FastAPI (servido con Uvicorn) y Pydantic para validar la API. Gemini con el SDK `google-genai` (cliente asíncrono) y búsqueda con `numpy` sobre ficheros cargados en memoria, sin base de datos. Dependencias con uv.

## Diseños

Las maquetas de todas las pantallas y el sistema de diseño están en `frontend/design/` (HTML estático con sus ilustraciones en `img/`). Úsalas como referencia visual al implementar: son maquetas, no código para copiar.

## Decisiones técnicas

Todas las decisiones técnicas las tomamos nosotros, no Claude. Cuando haya que decidir algo:

1. Explica las opciones y sus ventajas e inconvenientes, y di cuál recomiendas y por qué.
2. Espera a que la persona responsable de esa parte elija. No implementes una opción que no se haya elegido, ni cambies una decisión ya tomada sin preguntar.
3. Una vez elegida, anótala en el documento de decisiones: contexto, opciones consideradas, elección, motivo, quién decidió y fecha.

No toques código de la parte de la otra persona sin pedirlo antes.

Documento de decisiones: @docs/decisions.md

## Commits

- Usa [Conventional Commits](https://www.conventionalcommits.org/es/v1.0.0/): `tipo(ámbito): descripción`, con tipos como `feat`, `fix`, `docs`, `refactor`, `test`, `chore` o `style`. Por ejemplo: `feat(estudiantes): añadir pantalla del test`.
- Nunca añadas a Claude como coautor: nada de líneas `Co-Authored-By` de Claude en los commits ni de menciones a Claude Code en los PR.
- El autor y el committer de cada commit es siempre la persona que trabaja (su configuración de git). No cambies la configuración de git.
