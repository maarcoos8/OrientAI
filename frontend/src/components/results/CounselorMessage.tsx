import type { ReactNode } from 'react'
import Card from '../ui/Card'
import Counselor from '../ui/Counselor'

export default function CounselorMessage({ children }: { children: ReactNode }) {
  return (
    <section className="flex break-inside-avoid items-end gap-3 sm:gap-6">
      <Counselor />
      <Card className="min-w-0 rounded-bl-md p-5">
        <p>{children}</p>
      </Card>
    </section>
  )
}
