# OrientAI — Qué vamos a hacer

> Última actualización: 2 de diciembre de 2026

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

1. Responden a unas preguntas.
2. Pueden elegir cómo contestar:
   - **Escribiendo libremente.** Una IA que se descarga y funciona en su propio navegador entiende sus respuestas. Nada sale de su dispositivo.
   - **Con un test** de respuestas cerradas, si prefieren no usar IA o su dispositivo es lento.
3. Reciben varios caminos posibles, cada uno con una explicación de por qué encaja.

**Por qué así:** son menores, así que no enviamos sus respuestas a ningún servidor.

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
- **IA en el navegador** para la parte de estudiantes.
- **IA de Google (Gemini)** para la parte de adultos, con un límite de gasto.
- **Datos públicos** de profesiones y estudios (base europea de profesiones, oferta de carreras y FP).
- Empezamos con los estudios de **una sola comunidad autónoma**.

## De dónde sacamos los datos

### Los perfiles: el modelo RIASEC

Para relacionar a una persona con estudios y profesiones usamos el **modelo RIASEC**, el que usan muchos orientadores. Clasifica los intereses en seis tipos:

| Tipo | Le gusta… |
|---|---|
| **R**ealista | Trabajar con las manos, herramientas, máquinas, al aire libre |
| **I**nvestigador | Analizar, investigar, resolver problemas |
| **A**rtístico | Crear, diseñar, expresarse |
| **S**ocial | Ayudar, enseñar, cuidar a otras personas |
| **E**mprendedor | Liderar, convencer, organizar proyectos |
| **C**onvencional | Ordenar, gestionar datos, seguir procedimientos |

Cada persona, profesión y estudio tiene una puntuación en cada tipo. Recomendamos los caminos cuyo perfil más se parece al de la persona.

**De dónde sale cada perfil:**
- **Personas:** de sus respuestas (con el test o con la IA del navegador).
- **Profesiones:** de O\*NET, que ya tiene el perfil RIASEC de cada profesión.
- **Estudios:** no existe ninguna fuente que lo tenga. Lo calculamos nosotros a partir de las profesiones a las que lleva cada carrera o ciclo.

### Profesiones

| Fuente | Qué nos da | Cómo se obtiene |
|---|---|---|
| **ESCO** (Comisión Europea) | Lista de profesiones en español, con su descripción y lo que hay que saber hacer | Descarga gratuita en CSV o mediante API |
| **O\*NET** (EE. UU.) | El perfil RIASEC de cada profesión | Descarga gratuita (licencia Creative Commons) |
| **Tabla ESCO ↔ O\*NET** | Qué profesión de una base corresponde a cuál de la otra | La publica ESCO, descarga gratuita |

**Cómo los juntamos:** cada profesión de ESCO (en español) recibe el perfil RIASEC de su equivalente en O\*NET gracias a la tabla de equivalencias.

### Estudios

| Fuente | Qué nos da | Cómo se obtiene |
|---|---|---|
| **QEDU** (Ministerio) | Carreras, universidades, plazas, notas de corte e inserción laboral | Consulta en su web. No hay descarga de datos abiertos |
| **Universidades / distrito único de la comunidad** | Notas de corte oficiales | Documentos publicados cada curso |
| **Oferta oficial de FP** (Ministerio y consejería de educación) | Ciclos de grado medio y superior, y a qué profesiones llevan | Consulta en sus webs |

**Cómo lo hacemos:** como no hay descarga directa, recopilamos a mano los datos de **una sola comunidad autónoma**. Por eso empezamos solo por una.

### Limitaciones de los datos

- Los perfiles de O\*NET están pensados para el mercado de EE. UU. Sirven como referencia, pero no son perfectos para España.
- La tabla ESCO ↔ O\*NET no siempre encaja uno a uno: algunas profesiones tendrán un perfil aproximado.
- El perfil de cada estudio es una estimación nuestra.
- Las notas de corte cambian cada año: hay que indicar de qué curso son.

## Cosas a tener en cuenta

- **Términos de Google:** no permiten usar su IA en apps para menores, y en Europa exigen la versión de pago. Por eso la parte de estudiantes no la usa, y la de adultos va con un límite de gasto. Hay que revisar si los términos han cambiado.
- **La web es una demo:** lo indicamos claramente.

## Riesgos

| Riesgo | Qué hacemos |
|---|---|
| La IA del navegador entiende mal las respuestas en español | Probarla lo primero. Si falla, el test pasa a ser la opción principal |
| Reunir los datos de estudios y profesiones lleva mucho trabajo | Empezar con una sola comunidad autónoma |
| La descarga de la IA pesa mucho (unos 750 MB) | Es opcional y avisamos antes |
| Respuestas muy cortas dan malos resultados | Poner ejemplos bajo cada pregunta |

## Cómo comprobamos que funciona

- Que la IA del navegador entiende bien las respuestas en español.
- Que el test y la escritura libre dan resultados parecidos.
- Que cambiar solo el nombre de la persona no cambia las recomendaciones.
- Que las recomendaciones tienen sentido para perfiles de prueba.

## Reparto

**Francisco — Diseño y web**
- Diseño de la interfaz.
- Las pantallas de las dos partes.
- La IA en el navegador y el test.
- Comprobar que la IA del navegador funciona bien.

**Marcos — Datos e IA del servidor**
- Reunir los datos de profesiones y de estudios.
- La lógica que relaciona el perfil de la persona con sus posibles caminos.
- La búsqueda de profesiones y la conexión con la IA de Google.
- Las herramientas para comprobar que todo funciona.

**Acuerdos:**
- El primer día decidimos juntos cómo se guardan los datos y cómo se comunican las dos partes.
- Mientras Marcos reúne los datos, Francisco trabaja con unos de prueba.
- Francisco revisa la parte de búsqueda, porque ya ha hecho algo parecido.

## Pendiente

- [ ] Escribir las preguntas.
- [ ] Elegir las herramientas concretas de la web.
- [ ] Revisar los términos actuales de Google.
- [ ] Probar la IA del navegador con respuestas en español.
