import Button from '../ui/Button'

export default function ResultsActions() {
  return (
    <div className="flex flex-wrap items-center gap-x-3 gap-y-4 print:hidden">
      <Button onClick={() => window.print()}>
        <svg
          className="size-4.5"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          strokeWidth="2.2"
          strokeLinecap="round"
          strokeLinejoin="round"
          aria-hidden="true"
        >
          <path d="M12 4v11" />
          <path d="M7 10l5 5 5-5" />
          <path d="M5 20h14" />
        </svg>
        Descargar mis resultados
      </Button>
      <Button to="/" variant="secondary">
        Empezar de nuevo
      </Button>
    </div>
  )
}
