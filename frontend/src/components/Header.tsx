import { Link, useLocation } from 'react-router'

export default function Header() {
  const { pathname } = useLocation()
  return (
    <header className="mx-auto flex min-h-cabecera max-w-pagina flex-wrap items-center justify-between gap-4 px-6 py-7">
      <span className="flex items-center gap-2.5">
        <Link to="/" className="text-xl font-bold tracking-tight no-underline">
          orient<span className="text-coral">ai</span>
        </Link>
        <span className="rounded-full bg-beis px-2.5 py-0.5 text-xs font-semibold text-pizarra">Demo</span>
      </span>
      {/* Enlaza a secciones de la portada: en el resto de pantallas no sirve. */}
      {pathname === '/' && (
        <nav aria-label="Principal" className="flex flex-wrap gap-7 text-nota">
          <a href="/#como-funciona" className="text-pizarra no-underline">Cómo funciona</a>
          <a href="/#principios" className="text-pizarra no-underline">Principios</a>
        </nav>
      )}
    </header>
  )
}
