import { MAX_CARACTERES } from '../../questionnaire'
import ErrorMessage from './ErrorMessage'

type Props = {
  value?: string
  onChange: (texto: string) => void
  ejemplos: string
  rows?: number
  /** Sin él no se muestra el aviso: la pantalla lo pone en otro sitio. */
  error?: string
}

// Su etiqueta es un <label htmlFor="respuesta">, que pone cada pantalla.
export default function TextAnswer({ value = '', onChange, ejemplos, rows = 4, error }: Props) {
  return (
    <>
      <textarea
        id="respuesta"
        rows={rows}
        maxLength={MAX_CARACTERES}
        value={value}
        onChange={(e) => onChange(e.target.value)}
        aria-invalid={Boolean(error)}
        aria-describedby={error === undefined ? 'ejemplos' : 'ejemplos error'}
        className="w-full resize-y rounded-3xl border-2 border-arena-oscuro bg-white px-5 py-3 text-lg shadow-relieve sm:px-6 sm:py-5"
      />
      {error !== undefined && <ErrorMessage>{error}</ErrorMessage>}
      <p id="ejemplos" className="text-nota text-pizarra">
        Por ejemplo: {ejemplos}
      </p>
    </>
  )
}
