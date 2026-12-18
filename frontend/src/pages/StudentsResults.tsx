import { Navigate } from 'react-router'
import Bar from '../components/ui/Bar'
import Button from '../components/ui/Button'
import Card from '../components/ui/Card'
import CounselorMessage from '../components/results/CounselorMessage'
import ResultsActions from '../components/results/ResultsActions'
import ScreenTitle from '../components/ui/ScreenTitle'
import Tag from '../components/ui/Tag'
import { leerResultado } from '../questionnaire'
import { ramas, type Recomendacion } from '../students'

export default function StudentsResults() {
  const resultado: Recomendacion | null = leerResultado('estudiantes')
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
                <Tag>Tu rama principal</Tag>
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

      <CounselorMessage>
        No tienes que decidirlo hoy. Tómalo como un punto de partida y coméntalo con alguien de confianza o con un
        profesional de la orientación.
      </CounselorMessage>

      <ResultsActions />
    </div>
  )
}
