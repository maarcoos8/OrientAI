import type { ReactNode } from 'react'

const enfocar = (titulo: HTMLHeadingElement | null) => titulo?.focus()

// Recibe el foco al aparecer: la pantalla sube hasta él y los lectores de pantalla lo leen.
export default function ScreenTitle({ children }: { children: ReactNode }) {
  return (
    <h1 ref={enfocar} tabIndex={-1} className="text-2xl font-semibold tracking-tight outline-none sm:text-3xl">
      {children}
    </h1>
  )
}
