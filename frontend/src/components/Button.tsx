import type { ReactNode } from 'react'
import { Link } from 'react-router'

type Props = { to: string; children: ReactNode }

export default function Button({ to, children }: Props) {
  return (
    <Link
      to={to}
      className="inline-flex min-h-12 items-center rounded-full bg-coral px-6 font-semibold text-white no-underline shadow-relieve shadow-coral-oscuro pressable hover:bg-coral-hover hover:text-white"
    >
      {children}
    </Link>
  )
}
