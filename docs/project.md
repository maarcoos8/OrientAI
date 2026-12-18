# OrientAI — Qué vamos a hacer

> Última actualización: 18 de diciembre de 2026

## La idea

OrientAI es un orientador con IA que ayuda a la gente a decidir **qué estudiar** o **a qué dedicarse**.

Nació en el hackatón de Talent Land como orientador laboral. Ahora lo rehacemos como proyecto personal, para enseñar lo que sabemos hacer con IA.

**Qué cambia respecto al hackatón:**
- Quitamos la preparación de entrevistas y los cursos recomendados. Ya hay muchas herramientas que lo hacen.
- Nos centramos en orientar: ayudar a quien no sabe qué camino elegir.

## Para quién es

**Estudiantes de ESO y Bachillerato**
Les ayudamos a elegir rama, Bachillerato, carrera o FP.

**Adultos sin estudios superiores**
Les ayudamos a descubrir hacia qué profesiones orientar su búsqueda de empleo.

## Cómo funciona

### Estudiantes

1. Responden a unas preguntas escribiendo libremente.
2. La IA de Google (Gemini) interpreta sus respuestas.
3. Reciben las ramas de estudio ordenadas, cada una con su porcentaje de afinidad.

**Por qué así:** el texto libre se analiza con Gemini, como en adultos. Sus términos no permiten usarlo con menores, pero lo aceptamos porque es una demo privada (decisión 12).

### Adultos

1. Responden a unas preguntas escribiendo libremente.
2. El sistema busca las profesiones más afines en una base de datos de profesiones reales.
3. Una IA elige las que mejor encajan y explica por qué.

**Por qué así:** los resultados se basan en datos reales, no en lo que la IA "se invente".

## Principios

- **Sin registro.** No hace falta crear cuenta.
- **No guardamos respuestas.**
- **No preguntamos el género.**
- **Damos opciones, no órdenes.** Mostramos varios caminos para explorar, no una única respuesta.

## Con qué lo construimos

- **Web** pensada sobre todo para el móvil.
- **IA de Google (Gemini)** para las dos partes, con un límite de gasto.
- **Datos públicos** de profesiones (ESCO, la base de datos europea).

## De dónde sacamos los datos

### Estudiantes: el modelo RIASEC

Para relacionar a un estudiante con las ramas usamos el **modelo RIASEC**, el que usan muchos orientadores. Clasifica los intereses en seis tipos:

| Tipo | Le gusta… |
|---|---|
| **R**ealista | Trabajar con las manos, herramientas, máquinas, al aire libre |
| **I**nvestigador | Analizar, investigar, resolver problemas |
| **A**rtístico | Crear, diseñar, expresarse |
| **S**ocial | Ayudar, enseñar, cuidar a otras personas |
| **E**mprendedor | Liderar, convencer, organizar proyectos |
| **C**onvencional | Ordenar, gestionar datos, seguir procedimientos |

Gemini puntúa cada tipo a partir de las respuestas, y una tabla nuestra lo convierte en la afinidad con cada rama (decisión 17). Los ejemplos de estudios de cada rama están escritos a mano en la web.

### Adultos: las profesiones de ESCO

**ESCO** (Comisión Europea) es una lista de profesiones en español, con su descripción y lo que hay que saber hacer. Se descarga gratis en CSV. Nosotros añadimos a cada una el nivel de estudios que pide en España (decisión 19). Esta parte no usa RIASEC (decisión 2).

### Limitaciones de los datos

- Cuánto pesa cada tipo RIASEC en cada rama es una estimación nuestra.
- Los niveles de estudios de las profesiones se han puesto con conocimiento general, sin una fuente oficial.

## Cosas a tener en cuenta

- **Términos de Google:** no permiten usar su IA en apps para menores, y en Europa exigen la versión de pago. La parte de estudiantes la usa igualmente porque es una demo privada (decisión 12), y las dos van con un límite de gasto. Hay que revisar si los términos han cambiado.
- **La web es una demo:** lo indicamos claramente.

## Riesgos

| Riesgo | Qué hacemos |
|---|---|
| Gemini interpreta mal las respuestas de los estudiantes | Probarlo con los casos de ejemplo y ajustar el prompt |
| Respuestas muy cortas dan malos resultados | Poner ejemplos bajo cada pregunta |

## Cómo comprobamos que funciona

- Que Gemini interpreta bien las respuestas libres de los estudiantes.
- Que cambiar solo el nombre de la persona no cambia las recomendaciones.
- Que las recomendaciones tienen sentido para perfiles de prueba.

## Reparto

**Francisco — Diseño y web**
- Diseño de la interfaz.
- Las pantallas de las dos partes.
- La recomendación de estudiantes (texto libre con Gemini), incluido su endpoint en el backend.
- Comprobar que la recomendación de estudiantes funciona bien.

**Marcos — Datos e IA del servidor**
- Reunir los datos de profesiones.
- La lógica que relaciona el perfil de la persona con sus posibles caminos.
- La búsqueda de profesiones y la conexión con la IA de Google.
- Las herramientas para comprobar que todo funciona.

**Acuerdos:**
- El primer día decidimos juntos cómo se guardan los datos y cómo se comunican las dos partes.
- Mientras Marcos reúne los datos, Francisco trabaja con unos de prueba.
- Francisco revisa la parte de búsqueda, porque ya ha hecho algo parecido.
