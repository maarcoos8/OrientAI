import { useEffect } from 'react'
import { Link } from 'react-router'
import IllustrationBackground, { type Tone } from '../components/IllustrationBackground'
import Bar from '../components/Bar'
import Button from '../components/Button'
import Card from '../components/Card'
import { borrarTodo } from '../students'

// Las pantallas de adultos aún no existen.
const RUTA_ESTUDIANTES = '/estudiantes'
const RUTA_ADULTOS = '/adultos'

// Se entra por lo que se busca, no por quién se es: un adulto puede querer estudiar.
const objetivos: { to: string; texto: string; detalle: string; tone: Tone; img: string; alto: string }[] = [
  { to: RUTA_ESTUDIANTES, texto: 'Qué estudiar', detalle: 'Ramas de Bachillerato, FP o carrera', tone: 'amarillo', img: 'graduate', alto: 'h-11' },
  { to: RUTA_ADULTOS, texto: 'A qué dedicarme', detalle: 'Profesiones que no piden carrera', tone: 'menta', img: 'briefcase', alto: 'h-8' },
]

const pasos: { titulo: string; texto: string; tone: Tone; img: string }[] = [
  { titulo: '1. Cuéntanos sobre ti', texto: 'Responde con tus palabras a unas preguntas.', tone: 'melocoton', img: 'student-laptop' },
  { titulo: '2. La IA lo analiza', texto: 'Compara lo que nos cuentas con ramas de estudio o con profesiones reales.', tone: 'amarillo', img: 'idea' },
  { titulo: '3. Explora tus opciones', texto: 'Varios caminos ordenados de más a menos afines. Tú decides cuáles mirar.', tone: 'cielo', img: 'signpost' },
]

const ramasEjemplo = [
  { rama: 'Social', afinidad: 82 },
  { rama: 'Artes', afinidad: 71 },
  { rama: 'Ciencias', afinidad: 38 },
]

const profesionesEjemplo: { titulo: string; tone: Tone; img: string }[] = [
  { titulo: 'Mozo/a de almacén', tone: 'cielo', img: 'van' },
  { titulo: 'Operario/a de mantenimiento', tone: 'amarillo', img: 'tools' },
]

const principios: { titulo: string; texto: string; tone: Tone; img: string; alto: string }[] = [
  { titulo: 'Sin registro', texto: 'No hace falta crear una cuenta.', tone: 'cielo', img: 'door', alto: 'h-21' },
  { titulo: 'No guardamos respuestas', texto: 'Al cerrar la página, desaparecen.', tone: 'melocoton', img: 'padlock', alto: 'h-18' },
  { titulo: 'Sin estereotipos', texto: 'Solo cuentan tus intereses, no quién eres.', tone: 'amarillo', img: 'scale', alto: 'h-16' },
  { titulo: 'Opciones, no órdenes', texto: 'Varios caminos, nunca una única respuesta.', tone: 'menta', img: 'route', alto: 'h-20' },
]

export default function Home() {
  // Volver a la portada es empezar de nuevo: sin respuestas y desde arriba (el navegador conserva el scroll).
  useEffect(() => {
    borrarTodo()
    window.scrollTo({ top: 0, behavior: 'instant' })
  }, [])

  return (
    <>
      {/* Con la cabecera llena la pantalla. El hueco que sobra va más abajo que arriba. */}
      <section className="mx-auto grid min-h-[calc(100svh-var(--spacing-cabecera))] max-w-pagina grid-cols-1 grid-rows-[1fr_auto_3fr] px-6 pb-16">
        <div className="row-start-2 flex flex-wrap items-center gap-14">
          <div className="flex min-w-0 flex-[1_1_420px] flex-col gap-7">
            <h1 className="text-hero font-bold tracking-tight">¿No sabes qué estudiar o a qué dedicarte?</h1>
            <p className="max-w-130 text-xl text-pizarra">
              Responde unas preguntas y descubre hacia dónde enfocar tus estudios o qué profesiones encajan contigo.
            </p>
            <div className="grid max-w-140 grid-cols-[repeat(auto-fit,minmax(220px,1fr))] gap-3">
              {objetivos.map((p) => (
                <Link
                  key={p.to}
                  to={p.to}
                  className="flex items-center gap-4 rounded-3xl border-2 border-arena-oscuro bg-white px-5 py-4 no-underline shadow-relieve pressable hover:bg-beis"
                >
                  <IllustrationBackground tone={p.tone} variant="raised" className="size-14 flex-none items-center justify-center rounded-2xl">
                    <img src={`/img/${p.img}.png`} alt="" className={`${p.alto} w-auto max-w-full`} />
                  </IllustrationBackground>
                  <span className="flex flex-col">
                    <span className="text-lg font-semibold">{p.texto}</span>
                    <span className="text-sm text-pizarra">{p.detalle}</span>
                  </span>
                </Link>
              ))}
            </div>
          </div>
          <div className="flex min-w-0 flex-[1_1_380px] justify-center">
            <div className="relative flex aspect-square w-full max-w-125 items-center justify-center">
              <span aria-hidden="true" className="absolute inset-[4%] rounded-full bg-melocoton inset-shadow-suelo" />
              <span aria-hidden="true" className="absolute top-[6%] right-[2%] aspect-square w-[18%] rounded-full bg-mostaza" />
              <span aria-hidden="true" className="absolute bottom-[8%] left-0 aspect-square w-[22%] rounded-full bg-cielo" />
              <img src="/img/student-book.png" alt="" className="relative mt-[10%] h-auto w-[62%]" />
            </div>
          </div>
        </div>
      </section>

      <section id="como-funciona" className="bg-white">
        <div className="mx-auto flex max-w-pagina flex-col gap-12 px-6 py-16">
          <h2 className="text-3xl font-semibold tracking-tight">Cómo funciona</h2>
          <div className="grid grid-cols-[repeat(auto-fit,minmax(260px,1fr))] gap-6">
            {pasos.map((p) => (
              <div key={p.titulo} className="flex flex-col gap-4 rounded-4xl bg-crema px-4 pt-4 pb-7">
                <IllustrationBackground tone={p.tone} className="h-48 items-end justify-center rounded-3xl px-5 pt-5 pb-1.5">
                  <img src={`/img/${p.img}.png`} alt="" className="h-36 w-auto max-w-full" />
                </IllustrationBackground>
                <h3 className="mx-3 text-xl font-semibold">{p.titulo}</h3>
                <p className="mx-3 text-pizarra">{p.texto}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      <section className="mx-auto grid max-w-pagina grid-cols-[repeat(auto-fit,minmax(320px,1fr))] gap-6 px-6 py-16">
        <Card className="flex flex-col gap-4 p-9">
          <IllustrationBackground tone="menta" className="h-48 items-end justify-center rounded-3xl pt-5">
            <img src="/img/graduate.png" alt="" className="h-40 w-auto max-w-full" />
          </IllustrationBackground>
          <h2 className="text-2xl font-semibold tracking-tight">Descubre hacia qué rama enfocar tu camino</h2>
          <p className="text-pizarra">
            Te mostramos cuánto encaja contigo cada rama: ciencias, tecnología, artes, social… Sirve si piensas en
            Bachillerato, en una FP o en una carrera. Respondes con tus palabras.
          </p>
          <div aria-hidden="true" className="mt-2 flex flex-col gap-2.5 rounded-2xl bg-crema p-5">
            {ramasEjemplo.map((r, i) => (
              <div key={r.rama} className="flex items-center gap-3 text-sm">
                <span className="w-23">{r.rama}</span>
                <Bar value={r.afinidad} tone={i === 0 ? 'fuerte' : 'suave'} className="h-2 flex-1 bg-beis" />
                <span className="w-9 text-right font-semibold">{r.afinidad} %</span>
              </div>
            ))}
          </div>
          <div className="mt-auto">
            <Button to={RUTA_ESTUDIANTES}>Empezar</Button>
          </div>
        </Card>

        <Card className="flex flex-col gap-4 p-9">
          <IllustrationBackground tone="cielo" className="h-48 items-end justify-center rounded-3xl pt-5">
            <img src="/img/computer.png" alt="" className="h-38 w-auto max-w-full" />
          </IllustrationBackground>
          <h2 className="text-2xl font-semibold tracking-tight">Encuentra profesiones reales que encajan contigo</h2>
          <p className="text-pizarra">
            Buscamos entre las profesiones de la base de datos pública europea ESCO y te explicamos por qué cada una
            encaja con lo que nos has contado.
          </p>
          <div aria-hidden="true" className="mt-2 flex flex-col gap-2.5 rounded-2xl bg-crema p-5">
            {profesionesEjemplo.map((p) => (
              <div key={p.titulo} className="flex items-center gap-3 rounded-xl bg-white px-3.5 py-3 text-sm font-semibold">
                <IllustrationBackground tone={p.tone} variant="flat" className="size-9 flex-none items-center justify-center rounded-lg">
                  <img src={`/img/${p.img}.png`} alt="" className="max-h-6 max-w-6.5" />
                </IllustrationBackground>
                {p.titulo}
              </div>
            ))}
          </div>
          <div className="mt-auto">
            <Button to={RUTA_ADULTOS}>Empezar</Button>
          </div>
        </Card>
      </section>

      <section id="principios" className="bg-tinta text-white">
        <div className="mx-auto flex max-w-pagina flex-col gap-12 px-6 py-16">
          <h2 className="text-3xl font-semibold tracking-tight">Principios</h2>
          <div className="grid grid-cols-[repeat(auto-fit,minmax(220px,1fr))] gap-8">
            {principios.map((p) => (
              <div key={p.titulo} className="flex flex-col items-center gap-3.5 text-center">
                <IllustrationBackground tone={p.tone} variant="raised" className="size-34 items-center justify-center rounded-full">
                  <img src={`/img/${p.img}.png`} alt="" className={`${p.alto} w-auto`} />
                </IllustrationBackground>
                <strong className="text-lg font-semibold">{p.titulo}</strong>
                <span className="text-niebla">{p.texto}</span>
              </div>
            ))}
          </div>
        </div>
      </section>
    </>
  )
}
