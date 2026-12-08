# Decisiones

> Registro de decisiones técnicas del proyecto. Cada una indica si ya está **decidida** o es una **propuesta** que hay que acordar.
> Última actualización: 8 de diciembre de 2026.

## Resumen: lo que te afecta, Francisco

| Tema | Qué implica para la web | Estado |
|---|---|---|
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

**Estado:** decidido.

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

**Estado:** propuesta.

En la parte de adultos, Gemini extrae de las respuestas libres un perfil RIASEC. La búsqueda lo combina con la similitud de textos.

**Por qué:** el documento general no decía cómo se obtiene el perfil de un adulto. Así las dos partes usan la misma forma de medir.

**Te afecta si:** quieres mostrar el perfil (por ejemplo, un gráfico) en las dos partes. Propongo usar el **mismo formato** en estudiantes y adultos:

```json
{"R": 0.8, "I": 0.3, "A": 0.1, "S": 0.4, "E": 0.2, "C": 0.5}
```

Valores de 0 a 1.

---

## 3. Filtro por nivel de estudios

**Estado:** propuesta.

Las profesiones se clasifican en tres niveles:

| Nivel | Significado | Qué hacemos |
|---|---|---|
| `directo` | Accesible sin estudios superiores | Se recomienda |
| `con_fp` | Accesible con un ciclo de FP | Se recomienda, con una etiqueta |
| `requiere_universidad` | Requiere carrera | No se recomienda en la parte de adultos |

**Te afecta:** las profesiones `con_fp` deberían mostrar una etiqueta tipo **"requiere formación"**.

---

## 4. Perfil RIASEC aproximado

**Estado:** propuesta.

La tabla que une ESCO con O\*NET no siempre encaja una a una, así que algunas profesiones tienen un perfil estimado. Cada recomendación incluirá un campo `perfil_aproximado: true/false`.

**Te afecta:** opcional. Se puede usar para mostrar un aviso discreto o ignorarlo.

---

## 5. Contrato de la API de adultos

**Estado:** propuesta, para cerrar juntos.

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
- Mientras tanto puedes trabajar con una respuesta de prueba con este formato.

---

## 6. Preguntas de la parte de adultos

**Estado:** propuesta. Están pendientes en el documento general.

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

**Estado:** propuesta.

Propongo no pedir el nombre en ninguna de las dos partes. Si se pide para personalizar la interfaz, **no se envía a la API**.

**Por qué:** no aporta nada a la recomendación, y así evitamos que influya en los resultados. Una de las comprobaciones del proyecto es justo que cambiar el nombre no cambie las recomendaciones.

---

## 8. Avisos en la web

**Estado:** propuesta. Hay que revisar los textos exactos.

En la web debería aparecer:

- **Atribución de O\*NET:** su licencia (CC BY 4.0) obliga a citarlos.
- **Atribución de ESCO** (Comisión Europea).
- **Uso de Google en la parte de adultos:** nosotros no guardamos las respuestas, pero Google puede conservar las peticiones un tiempo para vigilar abusos. Conviene decirlo claramente, junto al aviso de que la web es una demo.

---

## 9. Otras decisiones internas (no afectan a la web)

**Estado:** propuestas de la parte de búsqueda.

- Los datos de ESCO y O\*NET se procesan una vez, sin conexión. La web nunca los descarga.
- La búsqueda se hace sin IA. Gemini solo elige entre las candidatas encontradas, y se comprueba en código que no se invente ninguna.
- Se diversifican los resultados para no recomendar variantes de la misma profesión.
- Modelo Flash de Gemini, con límite de gasto y respuestas en formato JSON fijo.

---

## 10. Duda abierta: ¿usar una base de datos vectorial?

**Estado:** duda abierta, para hablarla juntos.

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
- Tu experiencia previa: si ya usaste alguna, quizá te encaje mejor.

**En cualquier caso:** la búsqueda irá en una función propia (`buscar(vector_consulta, filtros)`), así que cambiar de una opción a otra más adelante solo toca esa función.
