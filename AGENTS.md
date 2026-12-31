# Tech Coach: rules for coding agents

Streamlit app that prepares a candidate for tech interviews, interviews them, grades the answers, and shows the results as an honest dashboard. It is also the semester project for a Data Visualization course. Full plan: `docs/PLAN.md`. Read only the section your task names.

## Stack
Python 3.11+, Streamlit (`st.navigation`), Pydantic v2, SQLAlchemy 2, pandas, Plotly, pytest, ruff. No PyTorch. No JavaScript, except the one live-call component.

## Layers (imports go downward only)
1. `app.py`, `views/`: Streamlit only. No API calls, SQL or score arithmetic.
2. `coach/services/`: use cases (prepare, interview, grade, analytics). Never imports streamlit.
3. `coach/llm/`, `coach/db/`, `coach/bank/`, `coach/viz/`: adapters. Never import streamlit.
4. `coach/domain/`: Pydantic models and pure functions. Imports nothing from the project.

## Rules
- Model names, limits and keys come from `coach/config.py`. Never write a model name anywhere else.
- Read keys from environment variables only (top-level Streamlit secrets appear there too). Never log, print, commit or send one to the browser.
- The LLM judges text. Python computes every score.
- Store scores as `points` and `max_points`, never as a percentage. Average by summing both, then dividing.
- Validate every structured LLM reply with Pydantic. Retry once, then raise a typed error the page can show.
- Never show a status, score or chart that was not measured. Missing data is drawn as missing, not as zero.
- Every bank question carries `source`, `source_url` and `license`.

## Charts
- The title states the finding, not the subject. Print the n on the chart.
- Bars start at zero. No dual axes, pies, radar charts or rainbow scales.
- Grey for context, one accent for the message. Colours come from `coach/viz/theme.py` only.

## Working style
- Do only the task given. List anything else you notice instead of changing it.
- Small typed functions. Comments explain why, not what.
- Tests never call a real API. Use the fake provider in `tests/fakes.py`.
- Commit messages: one plain line, no AI attribution or co-author lines.

## Check before you finish
`py -m ruff check .` then `py -m pytest -q`
