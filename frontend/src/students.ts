// Parte de estudiantes: preguntas y textos de las ramas.
import type { Pregunta } from './questionnaire'

// Tipos escritos a mano a partir de backend/app/students/schemas.py (decisión 26).
export type PreguntaId = 'aficiones' | 'asignaturas' | 'grupo' | 'no_gusta'
export type RamaId = 'social' | 'artes' | 'humanidades' | 'ciencias' | 'economia' | 'tecnologia'
export type Respuestas = Partial<Record<PreguntaId, string>>
export type Recomendacion = { ramas: { id: RamaId; afinidad: number }[] }

export const preguntas: Pregunta<PreguntaId>[] = [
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
