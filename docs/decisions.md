# Decisiones

> Registro de decisiones técnicas del proyecto. Cada una indica su estado (**decidida**, **propuesta** que hay que acordar o **duda abierta**) y quién la plantea. Cada uno decide sobre su parte: Marcos sobre el backend y el RAG de empleo, y Francisco sobre el frontend y la parte de estudiantes.
> Última actualización: 11 de diciembre de 2026.

## Resumen

| Decisión | Estado | Autor | Qué implica para la web |
|---|---|---|---|
| [1. Embeddings de Gemini](#1-embeddings-de-google-gemini) | Decidida | Marcos | No afecta |
| [2. RIASEC común](#2-perfil-riasec-también-para-adultos) | Propuesta | Marcos | Las dos partes usan el mismo formato de perfil |
| [3. Nivel de estudios](#3-filtro-por-nivel-de-estudios) | Propuesta | Marcos | Mostrar una etiqueta "requiere formación" en algunas profesiones |
| [4. Perfil aproximado](#4-perfil-riasec-aproximado) | Propuesta | Marcos | Opcional: indicar que el encaje es estimado |
| [5. Contrato de la API](#5-contrato-de-la-api-de-adultos) | Propuesta | Marcos | Forma de enviar las respuestas y de recibir las recomendaciones |
| [6. Preguntas de adultos](#6-preguntas-de-la-parte-de-adultos) | Propuesta | Marcos | Qué preguntas y ejemplos mostrar |
| [7. No pedir el nombre](#7-no-pedir-el-nombre) | Propuesta | Marcos | No poner ese campo en el formulario |
| [8. Avisos legales](#8-avisos-en-la-web) | Propuesta | Marcos | Citar a O\*NET y ESCO, y avisar del uso de Google |
| [9. Decisiones internas](#9-otras-decisiones-internas-no-afectan-a-la-web) | Propuesta | Marcos | No afecta |
| [10. Base de datos vectorial](#10-duda-abierta-usar-una-base-de-datos-vectorial) | Duda abierta | Marcos | No afecta, pero Marcos quiere la opinión de Francisco, que ya ha hecho algo parecido |
| [11. Stack del frontend](#11-stack-del-frontend) | Decidida | Francisco | Base técnica de la web |
| [12. Recomendación de estudiantes](#12-recomendación-de-la-parte-de-estudiantes) | Decidida | Francisco | Pantallas de test, texto libre y resultados de la parte de estudiantes |
| [13. Rutas del frontend](#13-rutas-del-frontend) | Decidida | Francisco | Cada pantalla tiene su URL y funciona el botón "atrás" |
| [14. Estructura del frontend](#14-estructura-del-frontend) | Decidida | Francisco | Cabecera y pie comunes; solo los colores del sistema de diseño |

---|---|---|
| [Contrato de la API](#5-contrato-de-la-api-de-adultos) | Forma de enviar las respuestas y de recibir las recomendaciones | Propuesta |
| [Preguntas de adultos](#6-preguntas-de-la-parte-de-adultos) | Qué preguntas y ejemplos mostrar | Propuesta |
| [No pedir el nombre](#7-no-pedir-el-nombre) | No poner ese campo en el formulario | Propuesta |
| [Nivel de estudios](#3-filtro-por-nivel-de-estudios) | Mostrar una etiqueta "requiere formación" en algunas profesiones | Propuesta |
| [Perfil aproximado](#4-perfil-riasec-aproximado) | Opcional: indicar que el encaje es estimado | Propuesta |
| [Avisos legales](#8-avisos-en-la-web) | Citar a O\*NET y ESCO, y avisar del uso de Google | Propuesta |
| [RIASEC común](#2-perfil-riasec-también-para-adultos) | Las dos partes usan el mismo formato de perfil | Propuesta |
| [Base de datos vectorial](#10-duda-abierta-usar-una-base-de-datos-vectorial) | No afecta a la web, pero quiero tu opinión porque ya has hecho algo parecido | Duda abierta |

---

## 1. Embeddings de Google (Gemini)

**Estado:** decidida · **Autor:** Marcos

Para la búsqueda de profesiones en la parte de adultos usamos el modelo de embeddings de Gemini, a través de Google AI Studio.

**Por qué:**
- Usa la misma clave y librería que la parte generativa.
- No hace falta un servidor con memoria para cargar un modelo propio.
- Las respuestas de los adultos ya se envían a Gemini, así que la privacidad no cambia.

**Para tener en cuenta:**
- No es obligatorio usar los embeddings del mismo proveedor que la IA generativa; lo elegimos por comodidad.
- El código se escribe para que el modelo de embeddings se pueda cambiar fácilmente. Si en el futuro probamos otro, no afecta a la web.
- Montamos la búsqueda nosotros. No usamos los servicios de RAG "ya hechos" de Google, porque necesitamos combinar la búsqueda con RIASEC y con el filtro de nivel.

---

## 2. Perfil RIASEC también para adultos

**Estado:** propuesta · **Autor:** Marcos

En la parte de adultos, Gemini extrae de las respuestas libres un perfil RIASEC. La búsqueda lo combina con la similitud de textos.

**Por qué:** el documento general no decía cómo se obtiene el perfil de un adulto. Así las dos partes usan la misma forma de medir.

**Afecta a la web si:** se quiere mostrar el perfil (por ejemplo, un gráfico) en las dos partes. Propongo usar el **mismo formato** en estudiantes y adultos:

```json
{"R": 0.8, "I": 0.3, "A": 0.1, "S": 0.4, "E": 0.2, "C": 0.5}
```

Valores de 0 a 1.

---

## 3. Filtro por nivel de estudios

**Estado:** propuesta · **Autor:** Marcos

Las profesiones se clasifican en tres niveles:

| Nivel | Significado | Qué hacemos |
|---|---|---|
| `directo` | Accesible sin estudios superiores | Se recomienda |
| `con_fp` | Accesible con un ciclo de FP | Se recomienda, con una etiqueta |
| `requiere_universidad` | Requiere carrera | No se recomienda en la parte de adultos |

**Afecta a la web:** las profesiones `con_fp` deberían mostrar una etiqueta tipo **"requiere formación"**.

---

## 4. Perfil RIASEC aproximado

**Estado:** propuesta · **Autor:** Marcos

La tabla que une ESCO con O\*NET no siempre encaja una a una, así que algunas profesiones tienen un perfil estimado. Cada recomendación incluirá un campo `perfil_aproximado: true/false`.

**Afecta a la web:** opcional. Se puede usar para mostrar un aviso discreto o ignorarlo.

---

## 5. Contrato de la API de adultos

**Estado:** propuesta · **Autor:** Marcos · Hay que cerrarla entre los dos.

```
POST /adultos/recomendar
```

**Petición:**
```json
{
  "respuestas": [
    {"pregunta_id": "experiencia", "texto": "He trabajado 10 años en un almacén..."}
  ]
}
```

**Respuesta:**
```json
{
  "perfil_riasec": {"R": 0.8, "I": 0.3, "A": 0.1, "S": 0.4, "E": 0.2, "C": 0.5},
  "recomendaciones": [
    {
      "esco_id": "http://data.europa.eu/esco/occupation/...",
      "titulo": "mecánico de mantenimiento industrial",
      "nivel": "directo",
      "encaje": 0.87,
      "explicacion": "Encaja porque comentas que te gusta arreglar cosas...",
      "perfil_aproximado": false
    }
  ]
}
```

**Detalles:**
- Se devuelven entre 5 y 8 recomendaciones.
- Cada respuesta tendrá una longitud máxima (por decidir, unos 1.000 caracteres). Conviene limitarla también en el formulario.
- La respuesta puede tardar varios segundos (dos llamadas a Gemini). Hace falta una pantalla de carga.
- Habrá un límite de peticiones por IP. Si se supera, la API devolverá un error 429 que la web debería mostrar con un mensaje amable.
- Mientras tanto, la web puede trabajar con una respuesta de prueba con este formato.

---

## 6. Preguntas de la parte de adultos

**Estado:** propuesta · **Autor:** Marcos · Las preguntas están pendientes en el documento general.

La calidad de las recomendaciones depende mucho de las preguntas. Propongo que cubran:

- Experiencia previa: trabajos que ha hecho.
- Qué le gustó y qué no de esos trabajos.
- Limitaciones físicas o de horario.
- Tipo de entorno que prefiere (al aire libre, oficina, con gente…).
- Qué no quiere hacer.

Cada pregunta con **ejemplos de respuesta debajo**, como ya dice el documento, porque las respuestas cortas dan malos resultados.

Cada pregunta necesita un `pregunta_id` fijo para la API.

---

## 7. No pedir el nombre

**Estado:** propuesta · **Autor:** Marcos

Propongo no pedir el nombre en ninguna de las dos partes. Si se pide para personalizar la interfaz, **no se envía a la API**.

**Por qué:** no aporta nada a la recomendación, y así evitamos que influya en los resultados. Una de las comprobaciones del proyecto es justo que cambiar el nombre no cambie las recomendaciones.

---

## 8. Avisos en la web

**Estado:** propuesta · **Autor:** Marcos · Hay que revisar los textos exactos.

En la web debería aparecer:

- **Atribución de O\*NET:** su licencia (CC BY 4.0) obliga a citarlos.
- **Atribución de ESCO** (Comisión Europea).
- **Uso de Google en la parte de adultos:** nosotros no guardamos las respuestas, pero Google puede conservar las peticiones un tiempo para vigilar abusos. Conviene decirlo claramente, junto al aviso de que la web es una demo.

---

## 9. Otras decisiones internas (no afectan a la web)

**Estado:** propuesta · **Autor:** Marcos · Son propuestas de la parte de búsqueda.

- Los datos de ESCO y O\*NET se procesan una vez, sin conexión. La web nunca los descarga.
- La búsqueda se hace sin IA. Gemini solo elige entre las candidatas encontradas, y se comprueba en código que no se invente ninguna.
- Se diversifican los resultados para no recomendar variantes de la misma profesión.
- Modelo Flash de Gemini, con límite de gasto y respuestas en formato JSON fijo.

---

## 10. Duda abierta: ¿usar una base de datos vectorial?

**Estado:** duda abierta · **Autor:** Marcos · Hay que hablarla entre los dos.

**La pregunta:** ¿guardamos los embeddings de las profesiones en una base de datos vectorial (Pinecone, Qdrant, Chroma, `pgvector`…) o basta con un fichero cargado en memoria y buscar con `numpy`?

**Argumentos para no usarla (de momento):**
- Son unas 3.000 profesiones: unos 9 MB de vectores (768 dimensiones). Caben de sobra en memoria.
- Comparar la consulta con las 3.000 tarda menos de un milisegundo, y la búsqueda es **exacta**. Las bases de datos vectoriales usan índices aproximados que pueden dejarse algún resultado.
- Los datos no cambian: se generan una vez con scripts y la web solo los lee.
- Combinar la búsqueda con RIASEC y el filtro de nivel es trivial en código.
- Una base de datos es otro servicio que alojar y mantener, con una llamada de red más en cada consulta.

**Argumentos para usarla:**
- Si el catálogo creciera mucho (por ejemplo, ofertas de empleo reales que cambian cada día).
- Si ya vamos a usar PostgreSQL para otra cosa: `pgvector` es una extensión, no un servicio nuevo.
- Valor de portfolio: demostrar que sabemos usar una.
- La experiencia previa de Francisco: si ya ha usado alguna, quizá encaje mejor.

**En cualquier caso:** la búsqueda irá en una función propia (`buscar(vector_consulta, filtros)`), así que cambiar de una opción a otra más adelante solo toca esa función.

---

## 11. Stack del frontend

**Estado:** decidida · **Autor:** Francisco

React + TypeScript + Vite, con Tailwind CSS para los estilos y la interfaz organizada por componentes.

Las dependencias se instalan con **pnpm** (`pnpm install`, `pnpm dev`).

**Por qué:**
- La web es casi toda interactiva (preguntas, test y resultados) y es una demo, así que no necesita posicionarse en buscadores. La ventaja principal de Astro, que también se consideró, aquí no aporta nada.
- TypeScript permite generar los tipos de la API a partir del OpenAPI de FastAPI: si cambia un campo en el backend, la web deja de compilar en lugar de fallar en la demo.
- Tailwind permite definir el sistema de diseño (colores, sombras…) una sola vez como tokens y usarlo en todas las pantallas.

---

## 12. Recomendación de la parte de estudiantes

**Estado:** decidida · **Autor:** Francisco

Perfil RIASEC con extracción estructurada. Es un MVP: se descartan la entrevista adaptativa (perfil bayesiano, preguntas elegidas por ganancia de información y Teoría de Respuesta al Ítem), porque necesita datos de calibración que no tenemos y es demasiado trabajo, y la clasificación con embeddings, porque demuestra poco.

**Cómo funciona:**
- **Test:** unas 12–18 preguntas cerradas, cada una ligada a una dimensión RIASEC. Se suman las respuestas por dimensión, sin IA.
- **Texto libre:** una sola llamada al LLM con salida estructurada que devuelve una puntuación por dimensión y una cita literal del estudiante que la justifica. El código descarta las citas que no aparecen en el texto.
- **Resultado:** los dos caminos dan el mismo perfil RIASEC (con el formato de la decisión 2), y una tabla fija lo convierte en el porcentaje de afinidad de cada rama. Las citas sirven como explicación.
- **Comprobación:** 8–10 respuestas de ejemplo escritas a mano con la rama esperada, en un test de Pytest.

**Por qué:** se diferencia del RAG de adultos (el LLM interpreta y el código decide) y se puede hacer en pocos días.

**Cambia respecto al documento general:** las respuestas libres de los estudiantes se envían a un LLM, en lugar de usar una IA que funciona en el navegador. Al ser una demo, la privacidad no es un requisito.

---

## 13. Rutas del frontend

**Estado:** decidida · **Autor:** Francisco · **Fecha:** 11 de diciembre de 2026

React Router (modo declarativo, con `BrowserRouter`) para navegar entre las pantallas.

**Opciones consideradas:**
- **React Router:** lo más habitual; cada pantalla tiene su URL y el botón "atrás" del navegador funciona. Añade una dependencia.
- **Estado de React con la pantalla actual:** sin dependencias, pero sin URLs ni botón "atrás".
- **TanStack Router:** rutas con tipos comprobados, pero más complejo de lo que necesita la web.

**Por qué:** es la opción estándar y da URLs y navegación del navegador sin trabajo extra.

---

## 14. Estructura del frontend

**Estado:** decidida · **Autor:** Francisco · **Fecha:** 11 de diciembre de 2026

- **Página base común:** una ruta de React Router (`components/Layout.tsx`) pinta la cabecera, el `<main>` y el pie; cada pantalla solo tiene su contenido. Alternativa descartada: que cada pantalla incluya su cabecera y pie, que obliga a repetirlos.
- **Solo los colores del sistema de diseño:** en `@theme` se quita la paleta de Tailwind (`--color-*: initial`), así que clases como `bg-red-500` no generan estilos. Si falta un color, se añade como token. Alternativa descartada: dejar la paleta y confiar en revisarlo a mano.

**Por qué:** menos código repetido al añadir pantallas, y la regla de no usar valores sueltos se cumple sola.
