const tones = { coral: 'bg-melocoton text-coral-hover', cielo: 'bg-cielo-claro' }

type Props = { tone?: keyof typeof tones; children: string }

export default function Tag({ tone = 'coral', children }: Props) {
  return <span className={`rounded-full px-2.5 py-0.5 text-xs font-semibold ${tones[tone]}`}>{children}</span>
}
