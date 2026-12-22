# 🧭 OrientAI

> **Not sure what to study or what to do for a living? Answer a few questions in your own words and OrientAI points you towards paths that fit you.**

OrientAI is an AI-powered guidance web app with two paths: one helps secondary-school students choose a field of study, and the other helps adults without higher education discover real jobs that suit them. It's a personal demo project by [Francisco](https://github.com/franra18) and [Marcos](https://github.com/maarcoos8) that started at the Talent Land hackathon. It isn't an official product.

[![Live demo](https://img.shields.io/badge/▶_Live_demo-orientai--demo.vercel.app-2563EB?style=for-the-badge&logo=vercel&logoColor=white)](https://orientai-demo.vercel.app/)
![React](https://img.shields.io/badge/React-20232A?style=for-the-badge&logo=react&logoColor=61DAFB)
![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?style=for-the-badge&logo=typescript&logoColor=white)
![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-06B6D4?style=for-the-badge&logo=tailwindcss&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![Gemini](https://img.shields.io/badge/Gemini-8E75B2?style=for-the-badge&logo=googlegemini&logoColor=white)

[![OrientAI home page](frontend/public/og.png)](https://orientai-demo.vercel.app/)

> ℹ️ The app, the code comments and the project docs are in Spanish.

---

## 📑 Table of Contents

- [Features](#-features)
- [How It Works](#️-how-it-works)
- [Tech Stack](#️-tech-stack)
- [Getting Started](#-getting-started)
- [Tests](#-tests)
- [Deployment](#️-deployment)
- [Documentation](#-documentation)
- [Credits](#-credits)

---

## ✨ Features

- **🎓 What should I study?** For secondary-school students (ESO and Bachillerato). They answer four questions in their own words and get six fields of study (social sciences, arts, humanities, sciences, economics and technology) ranked by affinity.
- **💼 What should I work as?** For adults without higher education. They describe their experience, what they don't want to do, their skills and their ideal work environment, and get real jobs from the European **ESCO** database that don't require a degree, each with an explanation of why it fits.
- **🔒 No sign-up and no stored answers.** It doesn't ask for your name or gender either.
- **📱 Mobile-first design**, with results you can save as a PDF.

---

## ⚙️ How It Works

### 🎓 Students: RIASEC profile with structured output

1. A single Gemini call reads the free-text answers and returns, with **structured output**, a score for each of the six **RIASEC** interest types (Realistic, Investigative, Artistic, Social, Enterprising, Conventional), each backed by a literal quote from the student.
2. The code **discards any score whose quote doesn't appear in the answers**, so the model can't make things up.
3. A fixed weight table turns the profile into an affinity percentage for each field. The LLM interprets; the code decides.

### 💼 Adults: retrieval-augmented recommendations over ESCO

1. **Gemini rewrites** the answers as a description of the person's ideal job, which also handles negations such as *"I don't want to deal with customers all day"*.
2. **Semantic search** with Gemini embeddings over the ESCO occupations, loaded in memory with NumPy (no vector database), picks 25 candidates with **MMR** for variety. Jobs that require a university degree are filtered out; those that need vocational training (FP) or a public exam are only shown if the person is willing to train.
3. **Gemini picks the best matches** and explains why each one fits. It also checks every pick against the person's constraints (schedule, physical effort, dealing with the public…), and the code drops the ones that clash.

The search and the prompts were tuned against a set of hand-written test profiles. Every decision, with the options considered and the measurements behind it, is recorded in [`docs/decisions.md`](docs/decisions.md).

---

## 🛠️ Tech Stack

| Area | Technology |
|---|---|
| **Frontend** | React 19, TypeScript, Vite, Tailwind CSS 4, React Router |
| **Backend** | Python, FastAPI, Pydantic, NumPy |
| **AI** | Google Gemini (`google-genai`, async client): generation with structured output and embeddings |
| **Data** | ESCO occupations (European Commission), with the education level each one requires in Spain |
| **Testing** | Pytest (API) and Playwright (questionnaire) |
| **Tooling** | uv, pnpm, oxlint |
| **Hosting** | Vercel (web and API in a single project) |

---

## 🚀 Getting Started

**Requirements:** [uv](https://docs.astral.sh/uv/), Node 22.12+, [pnpm](https://pnpm.io/) and a [Google AI Studio](https://aistudio.google.com/apikey) API key.

**API**, from `backend/`:

1. Copy `.env.example` to `.env` and set your key in `GEMINI_API_KEY`.
2. Run:

```bash
uv sync
uv run uvicorn app.main:app --reload
```

**Web**, from `frontend/` in another terminal:

```bash
pnpm install
pnpm dev
```

The web app opens at http://localhost:5173 and the API docs at http://localhost:8000/docs.

---

## 🧪 Tests

| From | Command | What it tests |
|---|---|---|
| `backend/` | `uv run pytest` | The API, without calling Gemini |
| `backend/` | `uv run pytest -m gemini` | The sample student answers, against the real Gemini API (uses quota) |
| `frontend/` | `pnpm test` | The questionnaire in the browser, without a backend (needs Chrome) |

---

## ☁️ Deployment

The web app and the API are deployed together on [Vercel](https://vercel.com/docs/services) as a single project configured in `vercel.json`: `/api` goes to the backend and everything else to the web app. The key goes in the project's `GEMINI_API_KEY` environment variable, and every push to `main` deploys a new version.

---

## 📚 Documentation

All in Spanish:

- [What the project is](docs/project.md)
- [Technical decisions](docs/decisions.md)
- [Mockups and design system](frontend/design/README.md)

---

## 🙌 Credits

| Who | Worked on |
|---|---|
| [**Francisco Ramírez Cañadas**](https://github.com/franra18) | Design, frontend and the students' recommendation |
| [**Marcos Luque Montiel**](https://github.com/maarcoos8) | Backend, ESCO data and the adults' job recommendations |

This service uses the [ESCO](https://esco.ec.europa.eu/) classification of the European Commission. Adapted version: we've modified some titles and selected a subset of occupations.

> ⚠️ OrientAI is a demo and its results are only a guide. It uses the free tier of Gemini, so Google may use the answers to improve its products. Don't include personal data in your answers.
