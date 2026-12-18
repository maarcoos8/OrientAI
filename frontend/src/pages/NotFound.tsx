import Button from '../components/ui/Button'
import IllustratedScreen from '../components/ui/IllustratedScreen'

export default function NotFound() {
  return (
    <IllustratedScreen
      tone="cielo"
      img="confused"
      imgClassName="h-31 sm:h-41"
      titulo="No hemos encontrado esta página"
      texto="Puede que la dirección esté mal escrita o que la página ya no exista."
    >
      <Button to="/">Ir al inicio</Button>
    </IllustratedScreen>
  )
}
