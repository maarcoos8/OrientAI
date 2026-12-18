import IllustratedScreen from '../ui/IllustratedScreen'

// El hueco de tres profesiones, cada una más tenue.
const huecos = [
  { color: 'bg-melocoton', opacidad: '', titulo: 'w-11/20', texto: 'w-4/5' },
  { color: 'bg-menta', opacidad: 'opacity-70', titulo: 'w-9/20', texto: 'w-7/10' },
  { color: 'bg-cielo-claro', opacidad: 'opacity-45', titulo: 'w-3/5', texto: 'w-3/4' },
]

export default function AdultsSearching() {
  return (
    <IllustratedScreen
      tone="cielo"
      img="briefcase"
      imgClassName="h-18 self-center sm:h-24"
      titulo="Buscando profesiones para ti"
      texto="Comparamos lo que nos has contado con más de mil profesiones reales. Tarda unos segundos."
    >
      <div aria-hidden="true" className="flex w-full flex-col gap-3">
        {huecos.map((h, i) => (
          <div key={h.color} className={`rounded-2xl bg-white px-4.5 py-4 ${h.opacidad}`}>
            <div
              className="flex animate-pulse items-center gap-3.5 motion-reduce:animate-none"
              style={{ animationDelay: `${i * 200}ms` }}
            >
              <span className={`size-10 flex-none rounded-xl ${h.color}`} />
              <span className="flex flex-1 flex-col gap-2">
                <span className={`h-2.5 rounded-full bg-arena ${h.titulo}`} />
                <span className={`h-2 rounded-full bg-beis ${h.texto}`} />
              </span>
            </div>
          </div>
        ))}
      </div>
    </IllustratedScreen>
  )
}
