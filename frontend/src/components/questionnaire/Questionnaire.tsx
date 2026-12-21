import { type FormEvent, type ReactNode, useEffect, useRef, useState } from 'react'
import { Link, Navigate, useLocation, useNavigate } from 'react-router'
import {
  guardarRespuestas,
  guardarResultado,
  type Itinerario,
  leerRespuestas,
  pedirRecomendacion,
} from '../../questionnaire'
import Bar from '../ui/Bar'
import Button from '../ui/Button'

type Pantalla<R> = { actual: number; respuestas: R; cambiar: (cambios: Partial<R>) => void; error: string }

type Props<R> = {
  itinerario: Itinerario
  /** Una por pantalla: devuelve el aviso de lo que falta por contestar, o '' si está completa. */
  comprobaciones: ((respuestas: R) => string)[]
  /** Da a las respuestas la forma que espera la API. */
  cuerpo: (respuestas: R) => object
  textoEnviar: string
  cargando: ReactNode
  children: (pantalla: Pantalla<R>) => ReactNode
}

// Una sola URL: la pregunta va en el estado del historial, así que "atrás" y recargar funcionan (decisión 18).
export default function Questionnaire<R extends object>(props: Props<R>) {
  const { itinerario, comprobaciones, cuerpo, textoEnviar, cargando, children } = props
  const navigate = useNavigate()
  const { state } = useLocation()
  const [respuestas, setRespuestas] = useState<R>(() => leerRespuestas(itinerario))
  const [error, setError] = useState('')
  const [enviando, setEnviando] = useState(false)
  const peticion = useRef<AbortController>(null)

  // Nunca más allá de la primera sin contestar, por ejemplo al volver atrás después de empezar de nuevo.
  const sinContestar = comprobaciones.findIndex((falta) => falta(respuestas))
  const pedida: number = state?.pregunta ?? 0
  const actual = sinContestar === -1 ? pedida : Math.min(pedida, sinContestar)
  const total = comprobaciones.length

  // Si se cambia de pregunta o de pantalla, se cancela el análisis y se quita el aviso.
  useEffect(
    () => () => {
      peticion.current?.abort()
      setError('')
    },
    [pedida],
  )

  function cambiar(cambios: Partial<R>) {
    const nuevas = { ...respuestas, ...cambios }
    setRespuestas(nuevas)
    guardarRespuestas(itinerario, nuevas)
    setError('')
  }

  async function analizar() {
    const { signal } = (peticion.current = new AbortController())
    setError('')
    setEnviando(true)
    try {
      const respuesta = await pedirRecomendacion(itinerario, cuerpo(respuestas), signal)
      if (respuesta.ok) {
        guardarResultado(itinerario, await respuesta.json())
        navigate(`/${itinerario}/resultados`)
        return
      }
      if (respuesta.status !== 429) throw new Error(`Error ${respuesta.status}`)
      const { detail } = await respuesta.json()
      setError(
        detail === 'limite_diario'
          ? 'Has llegado al límite de análisis de esta demo. Vuelve a probar mañana.'
          : 'Has hecho varios análisis seguidos. Espera un par de minutos y vuelve a probar.',
      )
    } catch {
      if (!signal.aborted) setError('No hemos podido analizar tus respuestas. Siguen aquí: inténtalo de nuevo.')
    }
    setEnviando(false)
  }

  const irA = (pregunta: number) => navigate(`/${itinerario}`, { state: { pregunta } })

  function siguiente(e: FormEvent) {
    e.preventDefault()
    const falta = comprobaciones[actual](respuestas)
    if (falta) setError(falta)
    else if (actual < total - 1) irA(actual + 1)
    else analizar()
  }

  // Se corrige también el historial: si no, al completar esta respuesta saltaría a la pedida a media palabra.
  if (actual !== pedida) return <Navigate to={`/${itinerario}`} replace state={{ pregunta: actual }} />
  if (enviando) return cargando

  const enlace = 'cursor-pointer text-nota text-pizarra underline hover:text-coral-hover'
  return (
    <form onSubmit={siguiente} className="mx-auto flex max-w-190 flex-col gap-4 px-6 pb-6 sm:gap-6">
      <div className="flex items-center gap-4">
        <span className="flex-none text-sm text-pizarra">
          Pregunta {actual + 1} de {total}
        </span>
        <Bar value={((actual + 1) / total) * 100} className="h-1 flex-1 bg-arena" />
      </div>

      {children({ actual, respuestas, cambiar, error })}

      <div className="flex items-center justify-between gap-4">
        {actual === 0 ? (
          <Link to="/" className={enlace}>
            Anterior
          </Link>
        ) : (
          <button type="button" onClick={() => irA(actual - 1)} className={enlace}>
            Anterior
          </button>
        )}
        <Button type="submit">{actual === total - 1 ? textoEnviar : 'Siguiente'}</Button>
      </div>

      <p className="text-sm text-pizarra">
        No incluyas datos personales como tu nombre, dirección o información de salud.
      </p>
    </form>
  )
}
