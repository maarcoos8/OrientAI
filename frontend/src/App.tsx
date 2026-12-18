import { BrowserRouter, Route, Routes } from 'react-router'
import Layout from './components/layout/Layout'
import AdultsQuestions from './pages/AdultsQuestions'
import AdultsResults from './pages/AdultsResults'
import Home from './pages/Home'
import NotFound from './pages/NotFound'
import StudentsQuestions from './pages/StudentsQuestions'
import StudentsResults from './pages/StudentsResults'

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<Layout />}>
          <Route index element={<Home />} />
          <Route path="estudiantes" element={<StudentsQuestions />} />
          <Route path="estudiantes/resultados" element={<StudentsResults />} />
          <Route path="adultos" element={<AdultsQuestions />} />
          <Route path="adultos/resultados" element={<AdultsResults />} />
          <Route path="*" element={<NotFound />} />
        </Route>
      </Routes>
    </BrowserRouter>
  )
}
