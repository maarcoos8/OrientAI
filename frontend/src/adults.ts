// Parte de adultos: preguntas, textos de los niveles y enlace a las ofertas.
import type { Pregunta } from './questionnaire'

// Tipos escritos a mano a partir de backend/app/adults/schemas.py (decisión 26).
export type TextoId = 'experiencia' | 'no_quiero' | 'habilidades' | 'entorno' | 'condiciones' | 'formacion_previa'
export type Respuestas = Partial<Record<TextoId, string>> & { acepta_formacion?: boolean }
export type Profesion = {
  esco_id: string
  titulo: string
  nivel: 'directo' | 'con_fp' | 'oposicion'
  explicacion: string
}
export type Resultado = { resumen: string; recomendaciones: Profesion[] }

/** Las de una por pantalla. La última pantalla junta `condiciones` y `acepta_formacion`. */
export const preguntas: (Pregunta<TextoId> & { opcional?: boolean })[] = [
  {
    id: 'experiencia',
    texto: '¿En qué has trabajado o de qué te has encargado, y qué parte te gustaba más?',
    ejemplos:
      '«En la tienda lo que más me gustaba era montar el escaparate» o «Cuidé de mi abuela y le organizaba las medicinas».',
  },
  {
    id: 'formacion_previa',
    texto: '¿Tienes algún curso, certificado o carné?',
    ejemplos: '«Carné de conducir B» o «Curso de prevención de riesgos laborales».',
    opcional: true,
  },
  {
    id: 'habilidades',
    texto: '¿Qué se te da bien, o para qué te suele pedir ayuda la gente?',
    ejemplos: '«Mis amigos me traen las bicis para que se las arregle» o «Se me da bien escuchar y calmar a la gente».',
  },
  {
    id: 'no_quiero',
    texto: '¿Qué no querrías tener que hacer en un trabajo?',
    ejemplos: '«Estar todo el día de cara al público» o «Me agobia hacer siempre lo mismo».',
  },
  {
    id: 'entorno',
    texto: '¿Dónde y cómo te gustaría trabajar?',
    ejemplos: '«Al aire libre y moviéndome», «En un taller, con un equipo pequeño» o «Con gente, pero por mi cuenta».',
  },
]

export const niveles: Record<Profesion['nivel'], { etiqueta?: string; frase?: string }> = {
  directo: {},
  con_fp: { etiqueta: 'Requiere formación', frase: 'Para trabajar de ello necesitas un ciclo de FP.' },
  oposicion: { etiqueta: 'Oposición' },
}

/** Busca el título sin la segunda forma: "Mozo/a de almacén" → "Mozo de almacén" (decisión 26). */
export const enlaceOfertas = (titulo: string) =>
  `https://www.linkedin.com/jobs/search/?${new URLSearchParams({
    keywords: titulo.replace(/\/\p{L}+/gu, ''),
    location: 'España',
  })}`
