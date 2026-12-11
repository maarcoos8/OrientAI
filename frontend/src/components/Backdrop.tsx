import type { ReactNode } from 'react'

// Fondo de ilustración con su borde inferior más oscuro, como un suelo.
const floorTones = {
  melocoton: 'bg-melocoton inset-shadow-melocoton-borde',
  amarillo: 'bg-amarillo inset-shadow-amarillo-borde',
  cielo: 'bg-cielo-claro inset-shadow-cielo-claro-borde',
  menta: 'bg-menta inset-shadow-menta-borde',
}
// "raised": el borde queda por fuera, debajo (iconos y círculos). "flat": sin borde.
const raisedTones = {
  melocoton: 'bg-melocoton shadow-melocoton-borde',
  amarillo: 'bg-amarillo shadow-amarillo-borde',
  cielo: 'bg-cielo-claro shadow-cielo-claro-borde',
  menta: 'bg-menta shadow-menta-borde',
}
const flatTones = {
  melocoton: 'bg-melocoton',
  amarillo: 'bg-amarillo',
  cielo: 'bg-cielo-claro',
  menta: 'bg-menta',
}

export type Tone = keyof typeof floorTones

type Props = {
  tone: Tone
  variant?: 'floor' | 'raised' | 'flat'
  className?: string
  children?: ReactNode
}

export default function Backdrop({ tone, variant = 'floor', className = '', children }: Props) {
  const style = {
    floor: `inset-shadow-suelo ${floorTones[tone]}`,
    raised: `shadow-relieve ${raisedTones[tone]}`,
    flat: flatTones[tone],
  }[variant]
  return <span className={`flex ${style} ${className}`}>{children}</span>
}
