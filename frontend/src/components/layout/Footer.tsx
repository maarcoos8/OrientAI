import EscoAttribution from './EscoAttribution'

export default function Footer() {
  return (
    <footer className="mx-auto flex max-w-pagina flex-wrap justify-between gap-4 px-6 py-8 text-sm text-pizarra">
      <p>
        Demo con resultados orientativos. <EscoAttribution />
      </p>
      <p>
        Tus respuestas se envían a la IA de Google (Gemini) para analizarlas. Nosotros no las guardamos, pero Google puede
        usarlas para mejorar sus productos y puede leerlas una persona.
      </p>
      <p>Proyecto de Francisco y Marcos</p>
    </footer>
  )
}
