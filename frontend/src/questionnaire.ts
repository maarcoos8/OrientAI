// Lo común a los dos itinerarios: validar respuestas, guardarlas en la pestaña y llamar a la API.

/** Da nombre a las rutas de la web (/adultos), a las de la API y a lo que se guarda. */
export type Itinerario = 'estudiantes' | 'adultos'
export type Pregunta<Id> = { id: Id; texto: string; ejemplos: string }

export const MIN_CARACTERES = 20
export const MAX_CARACTERES = 1000

/** El aviso si la respuesta es corta, o '' si vale. Como el backend: sin los espacios de los extremos, y un emoji cuenta como un carácter. */
export const faltaTexto = (texto = '') =>
  [...texto.trim()].length >= MIN_CARACTERES ? '' : `Cuéntanos un poco más: al menos ${MIN_CARACTERES} caracteres.`

// sessionStorage y no localStorage: la portada promete que al cerrar la página desaparecen.
const leer = (clave: string) => JSON.parse(sessionStorage.getItem(clave) ?? 'null')

export const leerRespuestas = (itinerario: Itinerario) => leer(`${itinerario}.respuestas`) ?? {}
export const leerResultado = (itinerario: Itinerario) => leer(`${itinerario}.resultado`)

export function guardarRespuestas(itinerario: Itinerario, respuestas: object) {
  sessionStorage.setItem(`${itinerario}.respuestas`, JSON.stringify(respuestas))
  sessionStorage.removeItem(`${itinerario}.resultado`) // ya no corresponde a lo que ha escrito
}

export function guardarResultado(itinerario: Itinerario, resultado: object) {
  sessionStorage.setItem(`${itinerario}.resultado`, JSON.stringify(resultado))
}

export const borrarTodo = () => sessionStorage.clear()

export const pedirRecomendacion = (itinerario: Itinerario, cuerpo: object, signal: AbortSignal) =>
  fetch(`/api/${itinerario}/recomendar`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(cuerpo),
    signal,
  })
