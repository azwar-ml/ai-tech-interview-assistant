# Tech Coach: project plan

Repo: `azwar-ml/ai-tech-interview-assistant`. Live app: `azwar-tech-coach.streamlit.app`. Written 31 December 2026.

## 1. Where the project is now

It is one chat page of about 130 lines with six interviewer personas. It loads without errors. It has no question bank, grading, saved history or charts.

| Problem | Evidence | Fixed in |
|---|---|---|
| Main AI model is no longer hosted | Hugging Face lists no provider for `Qwen/Qwen2.5-7B-Instruct` | Phase 0 |
| Backup AI model is retired | Groq shut down `llama-3.1-8b-instant` on 16 August 2026 | Phase 0 |
| Settings always says "Primary API: Connected" | Fixed text in `app.py`; nothing is checked | Phase 0 |
| A failure halfway through an answer garbles it | `llm_router.py` restarts on the backup and appends the new answer to the half already shown | Phase 0 |
| Chats vanish on refresh, though the app says they are saved | `chat_db.py` only uses session memory; `chat_history.db` is unused | Phase 1 |
| `venv/` is not ignored, and `__pycache__/` and `chat_history.db` are committed | `.gitignore` lists only `.env` and `chat_history.db` | Phase 0 |
| Answers are cut at 300 tokens | `max_tokens=300` in `llm_router.py` | Phase 0 |

## 2. What it becomes

One loop, four screens. Tech topics only.

1. **Prepare.** Pick a track and topic. Get a short lesson with references, an interactive figure, and practice questions with model answers.
2. **Interview.** An interviewer asks questions from the bank, follows up once when an answer is thin, and gets harder or easier as you go. Chat first, then voice.
3. **Results.** Every answer is checked against its key points. One dashboard shows the score, the weak topics and the evidence.
4. **Review.** Missed key points become the next study list, which leads back to Prepare.

**Tracks at launch:** Machine Learning and Data Science, Generative AI and RAG, System Design, SQL and Python. These are the tracks the open question sources cover. Cybersecurity, Next.js and academic interviews return once each has at least 30 reviewed questions.

## 3. How it covers the course

The app generates its own dataset, so every week's idea is used on real project data.

| Week | Idea | Where it appears |
|---|---|---|
| 1 | The question chooses the chart; one message per chart | Topic scores as sorted bars, titled with the finding |
| 2 | Preattentive colour, Gestalt, cognitive load | Grey for context, one accent on the weakest topic, five panels at most |
| 3 | Distributions, heatmaps, colour-blind safety | Topic by difficulty heatmap; palette tested with `vizlib` |
| 4 | Time series, gaps, windows | Score by session with a rolling mean, window declared, gaps left as gaps |
| 5 | Multivariate data | Parallel coordinates of the grading dimensions |
| 6 | Audit and clean unchecked data | Question bank import, with a decisions table |
| 7 | Linked dashboard, drill-down, the aggregate that lies | Results screen, and the "did you really improve?" panel |
| 8 | Missingness, duplicates, PCA | Question bank explorer |
| 9 | Regression from scratch, honest metrics | Readiness model built on your own `mylib.py`, with calibration |

Maps (second half of Week 5) are left out, because the app holds no location data. Say so in the presentation; a forced map would lose more marks than it earns.

**The centrepiece.** A learner's overall score can rise while every topic gets worse, because they moved to easier topics. Your Week 7 function `dashlib.rate_decomposition` detects this. On a made-up learner it gives:

| | Before | After |
|---|---|---|
| Overall score | 52.4% | 68.4% |
| SQL | 80% | 78% |
| Machine learning | 60% | 55% |
| System design | 40% | 38% |

The headline is up 16 points: +18.8 from choosing easier topics and −2.7 from real performance. An ordinary interview app would say "great progress". This one says what happened.

## 4. Architecture

Stay on Streamlit. The course toolkits are Python, the app is already deployed there, and the marks are for the visualization. The logic lives in `coach/`, which never imports Streamlit, so a Next.js front end can be added later without a rewrite.

```text
ai-tech-interview-assistant/
|-- app.py                     navigation, theme and sign-in only
|-- views/
|   |-- home.py
|   |-- prepare.py
|   |-- interview.py
|   |-- results.py
|   |-- question_bank.py       bank audit and explorer
|   `-- settings.py            real provider health checks
|-- coach/
|   |-- config.py              models, limits, keys
|   |-- domain/                models.py, scoring.py, interview_state.py
|   |-- llm/                   base.py, groq_provider.py, gemini_provider.py, router.py, prompts/
|   |-- db/                    engine.py, tables.py, repositories.py
|   |-- bank/                  sources/, clean.py, search.py
|   |-- services/              prepare.py, interview.py, grading.py, analytics.py
|   |-- viz/                   theme.py, charts.py, concepts/, course/
|   `-- voice/                 transcribe.py, live_token.py, component/
|-- data/                      raw/ (untouched), bank.parquet, DECISIONS.md, demo/
|-- scripts/                   build_bank.py, seed_demo.py, eval_grader.py
|-- tests/                     fakes.py, test_*.py
|-- docs/                      PLAN.md, CHARTS.md
|-- .streamlit/config.toml     theme
|-- .github/workflows/ci.yml   ruff and pytest
|-- AGENTS.md, CLAUDE.md, README.md, pyproject.toml, requirements.txt
```

**Storage.** SQLAlchemy with SQLite on your computer and hosted Postgres through `DATABASE_URL` online. Streamlit's cloud does not keep local files, so SQLite there would lose data on every restart.

**AI providers.** Groq `openai/gpt-oss-120b` first, a Gemini Flash model second. Two companies, so one retirement cannot take the app down again. The router may only switch provider before the first word is shown.

**Course toolkits.** `vizlib.py`, `dashlib.py` and `edalib.py` are your lecturer's and the course repo has no licence file. Ask before copying them into a public repo, keep them unmodified in `coach/viz/course/` (excluded from ruff), and credit him.

## 5. Data model

| Table | Key fields |
|---|---|
| `users` | id, email, created_at |
| `questions` | id, track, topic, difficulty (1–3), text, model_answer, key_points (list), source, source_url, license |
| `sessions` | id, user_id, track, mode (chat, voice, live), started_at, ended_at, is_demo |
| `answers` | id, session_id, question_id, text, is_followup, seconds_taken, created_at |
| `grades` | id, answer_id, points, max_points, correctness, depth, clarity, grader_model, prompt_version |
| `point_checks` | id, grade_id, key_point, verdict (hit, partial, missed), quote |

`grader_model` and `prompt_version` are stored because scores from two different graders must not share one trend line.

## 6. Question bank

Import open datasets instead of scraping Glassdoor or LeetCode, whose terms restrict it. Openly licensed questions can be shown in public and defended in a viva.

| Source | Licence | What it gives |
|---|---|---|
| `alexeygrigorev/data-science-interviews` | CC BY 4.0 | 165 theory questions in `theory.md`, most with answers, plus SQL and Python |
| `alirezadir/Machine-Learning-Interviews` | MIT | ML system design, plus LLM topics such as RAG, LoRA, KV cache and agents |
| `donnemartin/system-design-primer` | CC BY 4.0 | System design concepts and worked designs |
| `adithegod/asked_before_cs_interview_questions` (Hugging Face) | CC BY 4.0 | About 1,770 questions with subject and difficulty, no answers |

**Pipeline** (`scripts/build_bank.py`): download to `data/raw/`, parse, normalise topics, remove duplicates, flag missing answers, write `bank.parquet`. Every rule and its row count goes in `data/DECISIONS.md`, as in Week 6.

**Key points.** An LLM drafts 3 to 6 per question from the model answer. You review them. Only reviewed questions are used for grading. Launch target: 120 reviewed questions, 30 per track.

The company tags in the last source do not say how they were collected, so never display "asked at Google".

## 7. Grading

1. Send the question, its key points and the answer to the grader.
2. For each key point it returns hit, partial or missed, with a quote from the answer.
3. Python checks that the quote really appears in the answer. If it does not, that verdict is rejected and asked again once, then counted as missed.
4. Python computes the score: hit 2 points, partial 1, missed 0, out of 2 per key point.
5. Correctness, depth and clarity (0 to 4) are reported beside the score and never mixed into it.

**Check the grader.** Mark 40 answers yourself, run `scripts/eval_grader.py`, and publish the agreement (confusion matrix and weighted kappa) in the app. Most AI interview tools never show this, so it is your strongest answer to "how do you know the score is right?"

## 8. Figure library

The LLM never draws. It picks a figure ID and settings from a fixed library, so a figure cannot be invented or wrong. Each figure has one or two sliders and one sentence saying what to notice.

First 12: bias and variance, regularisation, gradient descent step size, ROC and threshold, precision and recall under class imbalance, confusion matrix, k-means, Big-O growth, cache hit rate and latency, consistent hashing, B-tree lookup against a full scan, RAG pipeline with chunk size.

## 9. Interview

Fixed stages: setup, ask, listen, optional follow-up (one at most), next question, wrap-up, report. The code controls the stages and the LLM only writes the words. Scores stay hidden until the end. Difficulty goes up after 75% or more and down after less than 40%.

| Level | How it works | Role |
|---|---|---|
| A. Chat | Typed answers, streamed questions | The base; always works |
| B. Push to talk | `st.audio_input`, then Whisper on Groq, then the same grader. The browser reads questions aloud | First voice version, and the demo's safety net |
| C. Live call | A small browser component talks to the Gemini Live API directly, using a short-lived token from the server | The headline feature |

For level C:
- Do not use `streamlit-webrtc`; on Streamlit's cloud it needs a separate TURN relay server.
- Keep each call under 9 minutes, because Gemini needs a reconnect at about 10.
- The transcript goes through the same grader as chat, so scores are comparable.
- Google may use free-tier audio to improve its products. Show that before the microphone opens and ask for consent.

## 10. Results dashboard

Reading order from top left:

1. **Headline**, written by rules from the data. Example: "System design is holding you back: 38% over 12 answers."
2. **Three tiles:** overall score, answers graded, key points missed most.
3. **Scores by topic:** sorted bars from zero, weakest in the accent colour, n on every bar.
4. **Progress by session:** points with a rolling mean, and gaps left visible.
5. **Did you really improve?** Real performance against topic mix (section 3). `rate_decomposition` raises an error when a topic appears in only one period, so compare shared topics only and list the ones left out.
6. **Topic by difficulty heatmap:** an untried cell says "not tried", never 0%.

Clicking a topic filters the rest and opens the answers behind it, with key points and quotes. Totals must match at every level; test this with `dashlib.drilldown_check`.

**Honesty rules.** Fewer than 5 answers on a topic: show the dots, no percentage. The readiness estimate stays hidden until there are 50 graded answers. Demo data is generated with a fixed seed and labelled "Demo data" on screen.

## 11. Phases

| Phase | Work | Tool | Done when |
|---|---|---|---|
| 0. Repair | Working models, real health check, clean repo | Copilot | The live app answers a question |
| 1. Skeleton | Folders, config, models, database, six empty pages, theme, CI | Copilot | `pytest` passes and every page opens |
| 2. Question bank | Import, clean, key points, decisions table | Claude Code | 120 reviewed questions, 30 per track |
| 3. Prepare | Lessons, references, 12 figures, practice | Claude Code | A full topic can be studied without the interview |
| 4. Interview and grader | Chat interview, grading, report | Claude Code | Grader agreement measured on 40 answers |
| 5. Results | Dashboard, drill-down, demo data | Claude Code | Totals reconcile and the reversal case is detected |
| 6. Voice | Push to talk, then live call | Claude Code | A 5-minute call gives a graded report |
| 7. Finish | Google sign-in, daily limits, README, demo script | Claude Code | A stranger can use it without help |

If time runs short, cut in this order: live call (keep push to talk), readiness model, PCA explorer. Never cut the grader check or the "did you really improve?" panel.

## 12. Presentation (5 minutes)

1. Study one topic and move a slider on its figure.
2. Take a two-question interview, by voice if the network allows.
3. Open the report and click a missed key point to show the quote.
4. Show the demo learner whose score rose while every topic fell.
5. Close with the grader's agreement against your own marking.
