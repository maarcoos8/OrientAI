type Props = { value: number; tone?: 'fuerte' | 'suave'; className: string }

// Barra decorativa: el valor se escribe siempre al lado. `className` da el alto y el fondo.
export default function Bar({ value, tone = 'fuerte', className }: Props) {
  return (
    <span aria-hidden="true" className={`block rounded-full ${className}`}>
      <span
        className={`block h-full rounded-full ${tone === 'fuerte' ? 'bg-coral' : 'bg-coral-suave'}`}
        style={{ width: `${value}%` }}
      />
    </span>
  )
}
