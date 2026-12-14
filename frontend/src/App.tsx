import { BrowserRouter, Route, Routes } from 'react-router'
import Layout from './components/Layout'
import Home from './pages/Home'
import StudentsQuestions from './pages/StudentsQuestions'
import StudentsResults from './pages/StudentsResults'

// La ruta /adultos se añade con sus pantallas.
export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<Layout />}>
          <Route index element={<Home />} />
          <Route path="estudiantes" element={<StudentsQuestions />} />
          <Route path="estudiantes/resultados" element={<StudentsResults />} />
        </Route>
      </Routes>
    </BrowserRouter>
  )
}
