# Copilot prompts: Phases 0 and 1

You have 176 credits, worth about $1.76. They reset at 5:00 AM Pakistan time on 1 January, when a new 200 arrive.

**To make them last**
- Use Agent mode in VS Code, and start a **new chat for every prompt**. A long chat re-sends its whole history each time.
- Paste the prompt as it is. The details are already in `AGENTS.md` and `docs/PLAN.md`.
- After each prompt, run the check, commit, then look at your usage page.
- Fix small errors by hand or with inline completions, which do not use credits.
- The caps below are budgets, not forecasts. If a prompt goes over its cap, stop it, commit what works, and carry on after the reset.

## Before you start (no credits)

Put `AGENTS.md` in the project's main folder and `PLAN.md` in a new `docs` folder. Then, in PowerShell, in the project folder:

```powershell
git checkout main
git pull
git checkout -b scale-up
git rm -r --cached __pycache__ chat_history.db
Add-Content .gitignore "`n__pycache__/`nvenv/`n.venv/`n*.db`n.streamlit/secrets.toml"
Set-Content CLAUDE.md "@AGENTS.md"
git add .gitignore AGENTS.md CLAUDE.md docs
git commit -m "Add project plan and clean tracked files"
```

## Prompt 1: repair the app (cap 25)

```text
Read AGENTS.md. Edit only llm_router.py, app.py, test_api.py and requirements.txt.

Both models in llm_router.py are gone, so the app cannot answer.
1. Remove Hugging Face completely. Use Groq with "openai/gpt-oss-120b" first and "openai/gpt-oss-20b" as backup. Put both names in constants at the top of llm_router.py for now.
2. These are reasoning models, so replace max_tokens=300 with max_completion_tokens=1500 and set reasoning_effort="low".
3. Switch to the backup only if the first model fails before any text has been yielded. If it fails after that, raise an error; never restart the answer.
4. Skip chunks whose choices list is empty.
5. Replace the fixed "Connected" and "Active" messages in settings_modal with a "Check connection" button that sends one short request and shows the real result. Correct the "saved securely in a local database" text: chats last only for this browser session.
6. Update test_api.py to test the same two models, importing the names from llm_router.py.
Do not restructure anything. Stop when done and list the changes in five lines or fewer.
```

Check: `py -m pip install -r requirements.txt`, then `py test_api.py`, then `py -m streamlit run app.py` and ask it one question.

Then put the fix live:

```powershell
git add -A
git commit -m "Replace retired models and add a real connection check"
git checkout main
git merge scale-up
git push
git checkout scale-up
```

## Prompt 2: skeleton and data models (cap 55)

```text
Read AGENTS.md, and sections 4 and 5 of docs/PLAN.md.

Create the folder structure in section 4. Write real code only for:
1. coach/config.py: Pydantic settings for model names, limits, DATABASE_URL and keys, read from the environment.
2. coach/domain/models.py: Pydantic models for every table in section 5, with enums for track, mode and verdict.
3. coach/domain/scoring.py: pure functions for the score in section 7 steps 3 and 4, plus a pooled score that sums points and max_points.
4. coach/db/: SQLAlchemy 2 tables for section 5, an engine that defaults to SQLite, and repositories to add and read sessions, answers and grades.
5. tests/ for scoring and the repositories, using in-memory SQLite.
Every other module gets a one-line docstring and nothing else. Add pyproject.toml with ruff and pytest settings. Leave app.py, chat_db.py and llm_router.py working and untouched.
Run ruff and pytest, fix failures, then stop.
```

## Prompt 3: AI provider layer (cap 40)

```text
Read AGENTS.md, and "AI providers" in section 4 of docs/PLAN.md.

1. coach/llm/base.py: a Provider protocol with stream(messages) and structured(messages, schema), and typed errors.
2. coach/llm/groq_provider.py and gemini_provider.py implement it. Use the google-genai package for Gemini. structured() validates with Pydantic and retries once.
3. coach/llm/router.py tries providers in order, and switches only before the first text is yielded. Add a health() method that reports each provider's real result.
4. tests/fakes.py: a fake provider that can succeed, fail at the start, or fail midway. Test all three through the router.
Move the logic out of llm_router.py, delete that file, and make app.py use the new router.
Run ruff and pytest, fix failures, then stop.
```

## Prompt 4: pages, theme and CI (cap 40)

```text
Read AGENTS.md, and sections 2 and 4 of docs/PLAN.md.

1. Turn app.py into navigation only, using st.navigation with the six pages in views/.
2. Move the current chat into views/interview.py with its behaviour unchanged, saving messages through coach/db instead of chat_db.py. Then delete chat_db.py.
3. The other pages get a title, one sentence on what the page will do, and an honest "Not built yet" note. No placeholder numbers or charts.
4. .streamlit/config.toml: a clean light theme, primary #0072B2, text #16202E, background #FFFFFF, secondary background #F4F7FA. No emoji in titles, buttons or navigation; use Material icons.
5. coach/viz/theme.py: the same colours plus accent #D55E00 and muted #9AA7B4, as a Plotly template.
6. .github/workflows/ci.yml: ruff and pytest on every push.
7. tests/test_app.py: open every page with streamlit.testing.v1.AppTest and assert there are no exceptions.
Run ruff and pytest, fix failures, then stop.
```

## If credits are left (cap 16)

```text
Read AGENTS.md. Rewrite README.md for a visitor: what the app does, how to run it on Windows, the folder layout, and which features are not built yet. Describe only what exists in the code. Under 60 lines, no emoji.
```

## Handover to Claude Code, when NS-AFIA is finished

```text
Read AGENTS.md and docs/PLAN.md. Phases 0 and 1 were built with Copilot. First review that work against the plan and tell me what is wrong or missing, without changing anything. Then wait for my go-ahead to start Phase 2, the question bank.
```
