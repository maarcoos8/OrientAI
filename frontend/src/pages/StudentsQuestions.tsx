import { type ChangeEvent, type FormEvent, useEffect, useRef, useState } from 'react'
import { Link, Navigate, useLocation, useNavigate } from 'react-router'
import IllustrationBackground from '../components/IllustrationBackground'
import Bar from '../components/Bar'
import Button from '../components/Button'
import ScreenTitle from '../components/ScreenTitle'
import StudentsAnalyzing from '../components/StudentsAnalyzing'
import {
  esValida,
  guardarRespuestas,
  guardarResultado,
  leerRespuestas,
  MAX_CARACTERES,
  MIN_CARACTERES,
  pedirRecomendacion,
  preguntas,
} from '../students'

// Una sola URL: la pregunta va en el estado del historial, así que "atrás" y recargar funcionan (decisión 18).
export default function StudentsQuestions() {
  const navigate = useNavigate()
  const { state } = useLocation()
  const [respuestas, setRespuestas] = useState(leerRespuestas)
  const [error, setError] = useState('')
  const [enviando, setEnviando] = useState(false)
  const peticion = useRef<AbortController>(null)

  // Nunca más allá de la primera sin contestar, por ejemplo al volver atrás después de empezar de nuevo.
  const sinContestar = preguntas.findIndex((p) => !esValida(respuestas[p.id]))
  const pedida: number = state?.pregunta ?? 0
  const actual = sinContestar === -1 ? pedida : Math.min(pedida, sinContestar)
  const { id, texto, ejemplos } = preguntas[actual]

  // Si se cambia de pregunta o de pantalla, se cancela el análisis y se quita el aviso.
  useEffect(
    () => () => {
      peticion.current?.abort()
      setError('')
    },
    [pedida],
  )

  function escribir(e: ChangeEvent<HTMLTextAreaElement>) {
    const nuevas = { ...respuestas, [id]: e.target.value }
    setRespuestas(nuevas)
    guardarRespuestas(nuevas)
    setError('')
  }

  async function analizar() {
    const { signal } = (peticion.current = new AbortController())
    setError('')
    setEnviando(true)
    try {
      const respuesta = await pedirRecomendacion(respuestas, signal)
      if (respuesta.ok) {
        guardarResultado(await respuesta.json())
        navigate('/estudiantes/resultados')
        return
      }
      setError(
        respuesta.status === 429
          ? 'Has hecho varios análisis seguidos. Espera un par de minutos y vuelve a probar.'
          : 'No hemos podido analizar tus respuestas. Siguen aquí: inténtalo de nuevo.',
      )
    } catch {
      if (!signal.aborted) setError('No hemos podido analizar tus respuestas. Siguen aquí: inténtalo de nuevo.')
    }
    setEnviando(false)
  }

  function siguiente(e: FormEvent) {
    e.preventDefault()
    if (!esValida(respuestas[id])) setError(`Cuéntanos un poco más: al menos ${MIN_CARACTERES} caracteres.`)
    else if (actual < preguntas.length - 1) navigate('/estudiantes', { state: { pregunta: actual + 1 } })
    else analizar()
  }

  // Se corrige también el historial: si no, al completar esta respuesta saltaría a la pedida a media palabra.
  if (actual !== pedida) return <Navigate to="/estudiantes" replace state={{ pregunta: actual }} />
  if (enviando) return <StudentsAnalyzing />

  const enlace = 'cursor-pointer text-nota text-pizarra underline hover:text-coral-hover'
  return (
    <form onSubmit={siguiente} className="mx-auto flex max-w-190 flex-col gap-4 px-6 pb-6 sm:gap-6">
      <div className="flex items-center gap-4">
        <span className="flex-none text-sm text-pizarra">
          Pregunta {actual + 1} de {preguntas.length}
        </span>
        <Bar value={((actual + 1) / preguntas.length) * 100} className="h-1 flex-1 bg-arena" />
      </div>

      <div className="flex items-center gap-4 sm:gap-7">
        <IllustrationBackground tone="melocoton" variant="raised" className="size-16 flex-none overflow-hidden sm:size-24 rounded-full">
          <img src="/img/counselor.png" alt="" className="size-full object-cover" />
        </IllustrationBackground>
        <div className="min-w-0 flex-1">
          <ScreenTitle key={id}>
            <label htmlFor="respuesta">{texto}</label>
          </ScreenTitle>
        </div>
      </div>

      <div className="flex flex-col gap-3">
        <textarea
          id="respuesta"
          rows={4}
          maxLength={MAX_CARACTERES}
          value={respuestas[id] ?? ''}
          onChange={escribir}
          aria-invalid={error !== ''}
          aria-describedby="ejemplos error"
          className="w-full resize-y rounded-3xl border-2 border-arena-oscuro bg-white px-5 py-3 text-lg shadow-relieve sm:px-6 sm:py-5"
        />
        <p id="error" role="alert" className="font-semibold text-coral-hover empty:hidden">
          {error}
        </p>
        <p id="ejemplos" className="text-nota text-pizarra">
          Por ejemplo: {ejemplos}
        </p>
      </div>

      <div className="flex items-center justify-between gap-4">
        {actual === 0 ? (
          <Link to="/" className={enlace}>
            Anterior
          </Link>
        ) : (
          <button type="button" onClick={() => navigate(-1)} className={enlace}>
            Anterior
          </button>
        )}
        <Button type="submit">{actual === preguntas.length - 1 ? 'Ver mis ramas' : 'Siguiente'}</Button>
      </div>

      <p className="text-sm text-pizarra">
        No incluyas datos personales como tu nombre, dirección o información de salud.
      </p>
    </form>
  )
}
