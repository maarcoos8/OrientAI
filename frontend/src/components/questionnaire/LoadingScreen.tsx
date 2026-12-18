import type { ReactNode } from 'react'
import IllustrationBackground, { type Tone } from '../ui/IllustrationBackground'
import ScreenTitle from '../ui/ScreenTitle'

type Props = { tone: Tone; img: string; imgClassName: string; titulo: string; texto: string; children: ReactNode }

export default function LoadingScreen({ tone, img, imgClassName, titulo, texto, children }: Props) {
  return (
    <div className="mx-auto flex max-w-150 flex-col items-center gap-6 px-6 pb-6 text-center">
      <IllustrationBackground tone={tone} variant="raised" className="size-36 items-end justify-center overflow-hidden rounded-full sm:size-48">
        <img src={`/img/${img}.png`} alt="" className={`w-auto ${imgClassName}`} />
      </IllustrationBackground>
      <div className="flex flex-col gap-3">
        <ScreenTitle>{titulo}</ScreenTitle>
        <p className="text-pizarra">{texto}</p>
      </div>
      {children}
    </div>
  )
}
