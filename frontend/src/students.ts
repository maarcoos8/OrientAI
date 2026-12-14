// Parte de estudiantes: preguntas, textos de las ramas, respuestas guardadas y llamada a la API.

// shortcut: tipos escritos a mano a partir de backend/app/students/schemas.py, generarlos del OpenAPI cuando crezca la API.
export type PreguntaId = 'aficiones' | 'asignaturas' | 'grupo' | 'no_gusta'
export type RamaId = 'social' | 'artes' | 'humanidades' | 'ciencias' | 'economia' | 'tecnologia'
export type Respuestas = Partial<Record<PreguntaId, string>>
export type Recomendacion = { ramas: { id: RamaId; afinidad: number }[] }

export const MIN_CARACTERES = 20
export const MAX_CARACTERES = 1000

export const preguntas: { id: PreguntaId; texto: string; ejemplos: string }[] = [
  {
    id: 'aficiones',
    texto: '¿En qué cosas se te pasa el tiempo volando?',
    ejemplos: '«Monto y desmonto cosas para ver cómo funcionan» o «Organizo los planes con mis amigos».',
  },
  {
    id: 'asignaturas',
    texto: '¿Qué asignaturas o temas te gustan más, y por qué?',
    ejemplos: '«Biología, porque quiero entender el cuerpo humano» o «Plástica, porque puedo inventar cosas».',
  },
  {
    id: 'grupo',
    texto: 'Cuando haces un trabajo en grupo, ¿qué parte prefieres hacer tú?',
    ejemplos: '«Reparto las tareas y miro que lleguemos a tiempo» o «Hago los dibujos y la presentación».',
  },
  {
    id: 'no_gusta',
    texto: '¿Qué es lo que más te aburre o menos te gusta hacer?',
    ejemplos: '«Memorizar fechas» o «Estar mucho rato sentado sin hacer nada con las manos».',
  },
]

export const ramas: Record<RamaId, { corto: string; nombre: string; descripcion: string; estudios: string }> = {
  social: {
    corto: 'Social',
    nombre: 'Social y educación',
    descripcion: 'Ayudar, explicar y acompañar a otras personas.',
    estudios: 'Bachillerato de Humanidades y Ciencias Sociales, FP de servicios socioculturales, magisterio o educación social.',
  },
  artes: {
    corto: 'Artes',
    nombre: 'Artes y diseño',
    descripcion: 'Crear, dibujar, diseñar o contar historias con imágenes.',
    estudios: 'Bachillerato de Artes, FP de artes gráficas o de imagen y sonido, diseño o bellas artes.',
  },
  humanidades: {
    corto: 'Humanidades',
    nombre: 'Humanidades y comunicación',
    descripcion: 'Lenguas, historia, escritura y medios.',
    estudios: 'Bachillerato de Humanidades y Ciencias Sociales, FP de imagen y sonido, periodismo, filología o historia.',
  },
  ciencias: {
    corto: 'Ciencias',
    nombre: 'Ciencias y salud',
    descripcion: 'Biología, química, medicina o medio ambiente.',
    estudios: 'Bachillerato de Ciencias y Tecnología, FP de sanidad o de química, enfermería o biología.',
  },
  economia: {
    corto: 'Economía',
    nombre: 'Economía y empresa',
    descripcion: 'Organizar, gestionar y emprender.',
    estudios: 'Bachillerato de Humanidades y Ciencias Sociales, FP de administración o de comercio y marketing, ADE o economía.',
  },
  tecnologia: {
    corto: 'Tecnología',
    nombre: 'Tecnología e ingeniería',
    descripcion: 'Programar, construir y entender cómo funcionan las máquinas.',
    estudios: 'Bachillerato de Ciencias y Tecnología, FP de informática, electricidad o mecánica, o una ingeniería.',
  },
}

/** Igual que el backend: sin contar los espacios de los extremos, y un emoji cuenta como un carácter. */
export const esValida = (texto = '') => [...texto.trim()].length >= MIN_CARACTERES

// sessionStorage y no localStorage: la portada promete que al cerrar la página desaparecen.
const RESPUESTAS = 'estudiantes.respuestas'
const RESULTADO = 'estudiantes.resultado'

export const leerRespuestas = (): Respuestas => JSON.parse(sessionStorage.getItem(RESPUESTAS) ?? '{}')
export const leerResultado = (): Recomendacion | null => JSON.parse(sessionStorage.getItem(RESULTADO) ?? 'null')

export function guardarRespuestas(respuestas: Respuestas) {
  sessionStorage.setItem(RESPUESTAS, JSON.stringify(respuestas))
  sessionStorage.removeItem(RESULTADO) // ya no corresponde a lo que ha escrito
}

export function guardarResultado(resultado: Recomendacion) {
  sessionStorage.setItem(RESULTADO, JSON.stringify(resultado))
}

export function borrarTodo() {
  sessionStorage.removeItem(RESPUESTAS)
  sessionStorage.removeItem(RESULTADO)
}

export const pedirRecomendacion = (respuestas: Respuestas, signal: AbortSignal) =>
  fetch('/api/estudiantes/recomendar', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(respuestas),
    signal,
  })
