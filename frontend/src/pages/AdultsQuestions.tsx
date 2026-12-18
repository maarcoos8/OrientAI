import { preguntas, type Respuestas } from '../adults'
import AdultsSearching from '../components/questionnaire/AdultsSearching'
import ErrorMessage from '../components/questionnaire/ErrorMessage'
import Questionnaire from '../components/questionnaire/Questionnaire'
import QuestionTitle from '../components/questionnaire/QuestionTitle'
import TextAnswer from '../components/questionnaire/TextAnswer'
import { faltaTexto } from '../questionnaire'

const comprobaciones = [
  ...preguntas.map(({ id, opcional }) => (respuestas: Respuestas) => (opcional ? '' : faltaTexto(respuestas[id]))),
  ({ acepta_formacion }: Respuestas) => (acepta_formacion === undefined ? 'Elige una de las dos opciones.' : ''),
]

const opcionesFormacion = [
  { valor: true, texto: 'Sí, aunque me lleve un par de años (una FP o una oposición)' },
  { valor: false, texto: 'Prefiero empezar a trabajar ya' },
]

const marcaOpcional = <span className="font-medium text-pizarra">(opcional)</span>

export default function AdultsQuestions() {
  return (
    <Questionnaire<Respuestas>
      itinerario="adultos"
      comprobaciones={comprobaciones}
      cuerpo={({ acepta_formacion, ...respuestas }) => ({ respuestas, acepta_formacion })}
      textoEnviar="Buscar profesiones"
      cargando={<AdultsSearching />}
    >
      {({ actual, respuestas, cambiar, error }) => {
        if (actual < preguntas.length) {
          const { id, texto, ejemplos, opcional } = preguntas[actual]
          return (
            <>
              <QuestionTitle
                key={id}
                titulo={
                  <label htmlFor="respuesta">
                    {texto} {opcional && marcaOpcional}
                  </label>
                }
              />
              <div className="flex flex-col gap-3">
                <TextAnswer value={respuestas[id]} onChange={(t) => cambiar({ [id]: t })} ejemplos={ejemplos} error={error} />
              </div>
            </>
          )
        }

        return (
          <>
            <QuestionTitle key="final" titulo="Para terminar">
              <p className="text-pizarra">Dos últimas preguntas antes de buscar profesiones.</p>
            </QuestionTitle>

            <div className="flex flex-col gap-3">
              <label htmlFor="respuesta" className="text-xl font-semibold">
                ¿Necesitas algún horario o condición en concreto? {marcaOpcional}
              </label>
              <TextAnswer
                rows={2}
                value={respuestas.condiciones}
                onChange={(t) => cambiar({ condiciones: t })}
                ejemplos="«No puedo trabajar de noche», «Prefiero no cargar peso» o «No tengo carné de conducir»."
              />
            </div>

            <fieldset aria-describedby="error">
              <legend className="mb-3 text-xl font-semibold">¿Estarías dispuesto/a a formarte para un nuevo trabajo?</legend>
              <div className="grid grid-cols-[repeat(auto-fit,minmax(240px,1fr))] gap-3">
                {opcionesFormacion.map(({ valor, texto }) => (
                  <label
                    key={texto}
                    className="flex min-h-16 cursor-pointer items-center gap-3 rounded-2xl border-2 border-arena bg-white px-5 py-2 font-medium shadow-tarjeta has-checked:border-coral has-checked:bg-melocoton has-checked:font-semibold has-checked:text-coral-hover has-checked:shadow-coral-oscuro"
                  >
                    <input
                      type="radio"
                      name="acepta_formacion"
                      checked={respuestas.acepta_formacion === valor}
                      onChange={() => cambiar({ acepta_formacion: valor })}
                      className="size-5 flex-none accent-coral"
                    />
                    {texto}
                  </label>
                ))}
              </div>
            </fieldset>
            <ErrorMessage>{error}</ErrorMessage>
          </>
        )
      }}
    </Questionnaire>
  )
}
