import type { ReactNode } from 'react'

type Props = { className?: string; children: ReactNode }

export default function Card({ className = '', children }: Props) {
  return (
    <div className={`rounded-3xl border-2 border-arena bg-white shadow-tarjeta ${className}`}>
      {children}
    </div>
  )
}
