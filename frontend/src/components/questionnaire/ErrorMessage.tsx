export default function ErrorMessage({ children }: { children: string }) {
  return (
    <p id="error" role="alert" className="font-semibold text-coral-hover empty:hidden">
      {children}
    </p>
  )
}
