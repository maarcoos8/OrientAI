// El cuestionario común, probado con la parte de estudiantes y una API simulada: no hace falta el backend.
import { expect, type Page, test } from '@playwright/test'

const ramas = ['artes', 'social', 'humanidades', 'ciencias', 'economia', 'tecnologia'].map((id, i) => ({
  id,
  afinidad: 80 - i * 10,
}))

const enPregunta = (page: Page, numero: number) => expect(page.getByText(`Pregunta ${numero} de 4`)).toBeVisible()
const enviar = (page: Page) => page.locator('button[type=submit]').click()

async function contestar(page: Page, cuantas: number) {
  await page.goto('/estudiantes')
  for (let numero = 1; numero <= cuantas; numero++) {
    await enPregunta(page, numero)
    await page.getByRole('textbox').fill('Una respuesta con más de veinte caracteres.')
    await enviar(page)
  }
}

test('volver atrás cancela el análisis, y al repetirlo salen los resultados', async ({ page }) => {
  let peticiones = 0
  await page.route('**/api/estudiantes/recomendar', async (ruta) => {
    peticiones++
    if (peticiones > 1) await ruta.fulfill({ json: { ramas } }) // la primera se queda sin respuesta
  })

  await contestar(page, 4)
  await expect(page.getByText('Pensando en tus respuestas')).toBeVisible()
  const cancelada = page.waitForEvent('requestfailed')
  await page.goBack()
  await cancelada
  await enPregunta(page, 3)

  await enviar(page)
  await enPregunta(page, 4)
  await enviar(page)
  await expect(page).toHaveURL('/estudiantes/resultados')
  await expect(page.getByRole('heading', { name: 'Artes y diseño' })).toBeVisible()
})

test('"Anterior" lleva a la pregunta anterior aunque el historial tenga una repetida', async ({ page }) => {
  await contestar(page, 3)
  await enPregunta(page, 4)
  await page.goBack()
  await enPregunta(page, 3)
  await page.goBack()
  await enPregunta(page, 2)
  await page.getByRole('textbox').fill('')
  await page.goForward() // falta la 2, así que no deja pasar a la 3
  await expect(page).toHaveURL('/estudiantes')
  await enPregunta(page, 2)

  await page.getByRole('button', { name: 'Anterior' }).click()
  await enPregunta(page, 1)
})

for (const [detail, mensaje] of [
  ['limite_por_minuto', 'Espera un par de minutos'],
  ['limite_diario', 'Vuelve a probar mañana'],
])
  test(`explica el ${detail}`, async ({ page }) => {
    await page.route('**/api/estudiantes/recomendar', (ruta) => ruta.fulfill({ status: 429, json: { detail } }))
    await contestar(page, 4)
    await expect(page.getByRole('alert')).toContainText(mensaje)
  })

test('una dirección desconocida muestra el aviso y lleva al inicio', async ({ page }) => {
  await page.goto('/no-existe')
  await expect(page.getByRole('heading', { name: 'No hemos encontrado esta página' })).toBeVisible()
  await page.getByRole('link', { name: 'Ir al inicio' }).click()
  await expect(page).toHaveURL('/')
})
