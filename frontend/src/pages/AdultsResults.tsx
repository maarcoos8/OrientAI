import { Navigate } from 'react-router'
import { enlaceOfertas, niveles, type Profesion, type Resultado } from '../adults'
import Button from '../components/ui/Button'
import Card from '../components/ui/Card'
import CounselorMessage from '../components/results/CounselorMessage'
import EscoAttribution from '../components/layout/EscoAttribution'
import ResultsActions from '../components/results/ResultsActions'
import ScreenTitle from '../components/ui/ScreenTitle'
import Tag from '../components/ui/Tag'
import { leerResultado } from '../questionnaire'

function Detalle({ profesion, principal }: { profesion: Profesion; principal?: boolean }) {
  const { etiqueta, frase } = niveles[profesion.nivel]
  return (
    <div className="min-w-0 flex-[1_1_300px]">
      <div className="flex flex-wrap items-center gap-x-2.5 gap-y-1">
        <h2 className={`font-semibold ${principal ? 'text-xl' : 'text-lg'}`}>{profesion.titulo}</h2>
        {principal && <Tag>Mejor encaje</Tag>}
        {etiqueta && <Tag tone="cielo">{etiqueta}</Tag>}
      </div>
      <p className="text-pizarra">
        {profesion.explicacion} {frase}
      </p>
    </div>
  )
}

// Con el título oculto, quien usa un lector de pantalla distingue un enlace de otro.
const textoOfertas = (titulo: string) => (
  <span>
    Ver ofertas<span className="sr-only"> de {titulo} en LinkedIn (se abre en otra pestaña)</span>
  </span>
)

export default function AdultsResults() {
  const resultado: Resultado | null = leerResultado('adultos')
  if (!resultado) return <Navigate to="/adultos" replace />

  const [principal, ...otras] = resultado.recomendaciones
  return (
    <div className="mx-auto flex max-w-205 flex-col gap-9 px-4 pt-6 pb-20 sm:px-6">
      <ScreenTitle>Profesiones que encajan contigo</ScreenTitle>

      <CounselorMessage>{resultado.resumen}</CounselorMessage>

      <section aria-label="Tus profesiones" className="flex flex-col gap-5">
        <div className="flex flex-wrap items-center gap-x-5 gap-y-4 rounded-3xl border-2 border-coral bg-white p-5 shadow-tarjeta shadow-coral-oscuro sm:p-6">
          <Detalle profesion={principal} principal />
          <div className="print:hidden">
            <Button to={enlaceOfertas(principal.titulo)} target="_blank">
              {textoOfertas(principal.titulo)}
            </Button>
          </div>
        </div>

        {otras.length > 0 && (
          <Card className="overflow-hidden">
            <ol start={2} aria-label="Otras profesiones" className="divide-y-2 divide-beis">
              {otras.map((p) => (
                <li key={p.esco_id} className="flex break-inside-avoid flex-wrap items-center gap-x-5 gap-y-3 p-5 sm:px-6">
                  <Detalle profesion={p} />
                  <a
                    href={enlaceOfertas(p.titulo)}
                    target="_blank"
                    className="flex-none text-nota font-semibold text-coral-hover underline print:hidden"
                  >
                    {textoOfertas(p.titulo)}
                  </a>
                </li>
              ))}
            </ol>
          </Card>
        )}
      </section>

      <ResultsActions />

      <p className="text-sm text-pizarra">
        Resultados orientativos. <EscoAttribution />
      </p>
    </div>
  )
}
