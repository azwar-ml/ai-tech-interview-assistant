# Tech Coach

Tech Coach is a Streamlit application for technical interview practice.
It provides a multi-chat interview interface and will grow into a prepare,
interview, results, and review loop for software and AI subjects.

## What exists now

- Six-page Streamlit navigation: Home, Prepare, Interview, Results,
  Question bank, and Settings.
- Groq and Gemini provider adapters with automatic failover.
- Browser-session chat history with create, rename, and delete controls.
- Pydantic models, SQLAlchemy support, scoring helpers, and health checks.

## Run on Windows

Python 3.11 or newer is required.

```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
py -m streamlit run app.py
```

Create a `.env` file in the project root for the providers you use:

```text
GROQ_API_KEY=your_groq_key
GEMINI_API_KEY=your_gemini_key
```

## Check providers

```powershell
py -m scripts.check_api
```

## Project layout

```text
app.py                 Streamlit navigation
views/                 Home, prepare, interview, results, bank, settings
coach/config.py        Environment settings
coach/domain/          Pydantic models and scoring
coach/db/              SQLAlchemy engine, tables and repositories
coach/llm/             Providers, prompts and router
coach/viz/theme.py     Plotly theme
scripts/check_api.py   Provider health script
tests/                 Scoring, repository, router and page tests
```

## Not built yet

Prepare, Results, and Question bank are not built. Database-backed interview
history, grading, charts, voice interview, and the readiness model are also
not implemented.
