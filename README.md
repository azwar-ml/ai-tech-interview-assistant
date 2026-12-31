# Tech Coach

Tech Coach is a Streamlit app for technical interview practice.
It provides a mock interview, evidence behind marks, a prepare page,
and an honest results dashboard.

## What exists now

- Home, Prepare, Interview, Results, and Settings pages.
- Groq and Gemini providers with before-first-text failover.
- Mock interviews with five starter questions and skipped answers.
- Evidence quotes, key-point marks, and retry for invalid quotes.
- Browser-session chat and finished interview results.
- A demo learner dashboard and interactive preparation figures.
- Real provider and marking health checks.

## Run on Windows

Python 3.11 or newer is required.

```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
py -m streamlit run app.py
```

Create a private `.env` file in the project root if you have provider keys:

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
views/                 Home, Prepare, Interview, Results, Settings
coach/config.py        Environment settings
coach/domain/          Pydantic models and scoring
coach/db/              SQLAlchemy engine, tables and repositories
coach/bank/            Starter question loading
coach/services/        Grading and analytics
coach/llm/             Providers, prompts and router
coach/viz/             Charts and interactive figures
scripts/check_api.py   Provider and marking health
tests/                 Scoring, bank, provider and page tests
```

## Still to come

- A full reviewed question bank
- Sign-in and persistent accounts
- Voice interviews
