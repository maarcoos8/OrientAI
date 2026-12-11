import { Outlet } from 'react-router'
import Footer from './Footer'
import Header from './Header'

// Página base: cabecera y pie comunes; cada pantalla se pinta en el Outlet.
export default function Layout() {
  return (
    <>
      <Header />
      <main>
        <Outlet />
      </main>
      <Footer />
    </>
  )
}
