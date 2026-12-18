import type { ReactNode } from 'react'
import { Link } from 'react-router'

const variantes = {
  primary: 'bg-coral text-white shadow-coral-oscuro hover:bg-coral-hover hover:text-white',
  secondary: 'border-2 border-arena-oscuro text-tinta hover:bg-beis hover:text-tinta',
}

type Props = {
  /** Con `to` es un enlace; sin él, un botón. */
  to?: string
  /** Solo para enlaces: se abre en otra pestaña. */
  target?: '_blank'
  type?: 'button' | 'submit'
  variant?: keyof typeof variantes
  onClick?: () => void
  children: ReactNode
}

export default function Button({ to, target, type = 'button', variant = 'primary', onClick, children }: Props) {
  const className = `inline-flex min-h-12 cursor-pointer items-center gap-2.5 rounded-full px-6 font-semibold no-underline shadow-relieve pressable ${variantes[variant]}`
  return to ? (
    <Link to={to} target={target} onClick={onClick} className={className}>
      {children}
    </Link>
  ) : (
    <button type={type} onClick={onClick} className={className}>
      {children}
    </button>
  )
}
