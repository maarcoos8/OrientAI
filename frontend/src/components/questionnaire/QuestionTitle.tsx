import type { ReactNode } from 'react'
import Counselor from '../ui/Counselor'
import ScreenTitle from '../ui/ScreenTitle'

type Props = { titulo: ReactNode; children?: ReactNode }

export default function QuestionTitle({ titulo, children }: Props) {
  return (
    <div className="flex items-center gap-4 sm:gap-7">
      <Counselor />
      <div className="min-w-0 flex-1">
        <ScreenTitle>{titulo}</ScreenTitle>
        {children}
      </div>
    </div>
  )
}
