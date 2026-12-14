import { Outlet, useLocation } from 'react-router'
import Footer from './Footer'
import Header from './Header'

// Página base: cabecera común y, solo en la portada, el pie; cada pantalla se pinta en el Outlet.
export default function Layout() {
  const { pathname } = useLocation()
  return (
    <>
      <Header />
      <main>
        <Outlet />
      </main>
      {pathname === '/' && <Footer />}
    </>
  )
}
