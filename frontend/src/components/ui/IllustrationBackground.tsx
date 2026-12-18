import type { ReactNode } from 'react'

// Cada color lleva el de sus dos bordes; solo se ve el que activa la variante.
const tones = {
  melocoton: 'bg-melocoton shadow-melocoton-borde inset-shadow-melocoton-borde',
  amarillo: 'bg-amarillo shadow-amarillo-borde inset-shadow-amarillo-borde',
  cielo: 'bg-cielo-claro shadow-cielo-claro-borde inset-shadow-cielo-claro-borde',
  menta: 'bg-menta shadow-menta-borde inset-shadow-menta-borde',
}
// "floor": borde por dentro, como un suelo. "raised": por fuera, debajo (iconos y círculos). "flat": sin borde.
const variants = { floor: 'inset-shadow-suelo', raised: 'shadow-relieve', flat: '' }

export type Tone = keyof typeof tones

type Props = {
  tone: Tone
  variant?: keyof typeof variants
  className?: string
  children?: ReactNode
}

// Fondo de color de las ilustraciones.
export default function IllustrationBackground({ tone, variant = 'floor', className = '', children }: Props) {
  return <span className={`flex ${variants[variant]} ${tones[tone]} ${className}`}>{children}</span>
}
