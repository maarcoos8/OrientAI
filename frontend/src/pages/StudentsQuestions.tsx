import Questionnaire from '../components/questionnaire/Questionnaire'
import QuestionTitle from '../components/questionnaire/QuestionTitle'
import StudentsAnalyzing from '../components/questionnaire/StudentsAnalyzing'
import TextAnswer from '../components/questionnaire/TextAnswer'
import { faltaTexto } from '../questionnaire'
import { preguntas, type Respuestas } from '../students'

const comprobaciones = preguntas.map(({ id }) => (respuestas: Respuestas) => faltaTexto(respuestas[id]))

export default function StudentsQuestions() {
  return (
    <Questionnaire<Respuestas>
      itinerario="estudiantes"
      comprobaciones={comprobaciones}
      cuerpo={(respuestas) => respuestas}
      textoEnviar="Ver mis ramas"
      cargando={<StudentsAnalyzing />}
    >
      {({ actual, respuestas, cambiar, error }) => {
        const { id, texto, ejemplos } = preguntas[actual]
        return (
          <>
            <QuestionTitle key={id} titulo={<label htmlFor="respuesta">{texto}</label>} />
            <div className="flex flex-col gap-3">
              <TextAnswer value={respuestas[id]} onChange={(t) => cambiar({ [id]: t })} ejemplos={ejemplos} error={error} />
            </div>
          </>
        )
      }}
    </Questionnaire>
  )
}
