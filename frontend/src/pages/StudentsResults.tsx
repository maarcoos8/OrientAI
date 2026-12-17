import { Navigate } from 'react-router'
import IllustrationBackground from '../components/IllustrationBackground'
import Bar from '../components/Bar'
import Button from '../components/Button'
import Card from '../components/Card'
import ScreenTitle from '../components/ScreenTitle'
import { borrarTodo, leerResultado, ramas } from '../students'

export default function StudentsResults() {
  const resultado = leerResultado()
  if (!resultado) return <Navigate to="/estudiantes" replace />

  const [principal, ...otras] = resultado.ramas
  if (principal.afinidad === 0) {
    return (
      <div className="mx-auto flex max-w-205 flex-col items-start gap-6 px-6 pt-8 pb-24">
        <ScreenTitle>Necesitamos saber un poco más de ti</ScreenTitle>
        <p className="text-pizarra">
          Con lo que has escrito no hemos encontrado pistas sobre tus intereses. Prueba a contar qué te gusta hacer y por qué.
        </p>
        <Button to="/estudiantes">Cambiar mis respuestas</Button>
      </div>
    )
  }

  const { nombre, descripcion, estudios } = ramas[principal.id]
  return (
    <div className="mx-auto flex max-w-205 flex-col gap-9 px-4 pt-6 pb-20 sm:px-6">
      <ScreenTitle>Hacia dónde puedes enfocar tu camino</ScreenTitle>

      <section aria-label="Tus ramas" className="flex flex-col gap-5">
        <div className="flex flex-col gap-3.5 rounded-3xl border-2 border-coral bg-white p-5 shadow-tarjeta shadow-coral-oscuro sm:p-6">
          <div className="flex items-start justify-between gap-4">
            <div className="min-w-0">
              <div className="flex flex-wrap items-center gap-x-2.5 gap-y-2">
                <h2 className="text-xl font-semibold">{nombre}</h2>
                <span className="rounded-full bg-melocoton px-2.5 py-0.5 text-xs font-semibold text-coral-hover">
                  Tu rama principal
                </span>
              </div>
              <p className="text-pizarra">{descripcion}</p>
            </div>
            <span className="flex-none text-3xl font-bold tracking-tight">{principal.afinidad} %</span>
          </div>
          <Bar value={principal.afinidad} className="h-2.5 bg-beis" />
          <p className="text-nota text-pizarra">Por ejemplo: {estudios}</p>
        </div>

        <Card className="overflow-hidden">
          <ol start={2} aria-label="Otras ramas" className="divide-y-2 divide-beis">
            {otras.map(({ id, afinidad }) => (
              <li key={id} className="flex break-inside-avoid flex-col gap-3 p-5 sm:px-6">
                <div className="flex items-start justify-between gap-4">
                  <div className="min-w-0">
                    <h2 className="text-lg font-semibold">{ramas[id].nombre}</h2>
                    <p className="text-pizarra">{ramas[id].descripcion}</p>
                  </div>
                  <span className="flex-none text-xl font-bold">{afinidad} %</span>
                </div>
                <Bar value={afinidad} tone="suave" className="h-1.5 bg-beis" />
              </li>
            ))}
          </ol>
        </Card>
      </section>

      <section className="flex break-inside-avoid items-end gap-3 sm:gap-6">
        <IllustrationBackground tone="melocoton" variant="raised" className="size-16 flex-none overflow-hidden rounded-full sm:size-24">
          <img src="/img/counselor.png" alt="" className="size-full object-cover" />
        </IllustrationBackground>
        <Card className="rounded-bl-md p-5">
          <p>
            No tienes que decidirlo hoy. Tómalo como un punto de partida y coméntalo con alguien de confianza o con un
            profesional de la orientación.
          </p>
        </Card>
      </section>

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
        <Button to="/" variant="secondary" onClick={borrarTodo}>
          Empezar de nuevo
        </Button>
      </div>
    </div>
  )
}
