import { ramas } from '../../students'
import IllustratedScreen from '../ui/IllustratedScreen'

export default function StudentsAnalyzing() {
  return (
    <IllustratedScreen
      tone="amarillo"
      img="thinking"
      imgClassName="h-31 sm:h-41"
      titulo="Pensando en tus respuestas"
      texto="Estamos comparando lo que nos has contado con cada rama. Tarda unos segundos."
    >
      <ul className="grid w-full grid-cols-[repeat(auto-fit,minmax(140px,1fr))] gap-3">
        {Object.values(ramas).map((r, i) => (
          <li key={r.corto} className="flex items-center gap-2.5 rounded-xl bg-white px-4 py-3.5 text-sm font-semibold">
            <span
              className="size-2.5 flex-none animate-pulse rounded-full bg-coral motion-reduce:animate-none"
              style={{ animationDelay: `${i * 200}ms` }}
            />
            {r.corto}
          </li>
        ))}
      </ul>
    </IllustratedScreen>
  )
}
