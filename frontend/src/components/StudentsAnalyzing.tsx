import { ramas } from '../students'
import IllustrationBackground from './IllustrationBackground'
import ScreenTitle from './ScreenTitle'

export default function StudentsAnalyzing() {
  return (
    <div className="mx-auto flex max-w-150 flex-col items-center gap-6 px-6 pb-6 text-center">
      <IllustrationBackground tone="amarillo" variant="raised" className="size-36 items-end justify-center overflow-hidden rounded-full sm:size-48">
        <img src="/img/thinking.png" alt="" className="h-31 w-auto sm:h-41" />
      </IllustrationBackground>
      <div className="flex flex-col gap-3">
        <ScreenTitle>Pensando en tus respuestas</ScreenTitle>
        <p className="text-pizarra">Estamos comparando lo que nos has contado con cada rama. Tarda unos segundos.</p>
      </div>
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
    </div>
  )
}
