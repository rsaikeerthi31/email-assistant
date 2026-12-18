# Email Assistant (LangChain + Groq + Streamlit)

Paste or upload an email; the app summarizes it (purpose, urgency, action items)
and drafts three replies (professional, friendly, concise). It never sends email.

## How the chains work (`chains.py`)

| Chain | Pipeline | Output |
|---|---|---|
| 1. Summary | `summary_prompt \| model \| StrOutputParser()` | markdown summary |
| 2. Reply | `reply_prompt \| model \| JsonOutputParser()` | `{professional, friendly, concise}` |
| 3. Combined | `RunnablePassthrough.assign(summary=…) \| RunnablePassthrough.assign(replies=…)` | email + summary + replies |

The combined chain runs the summary first and passes it into the reply prompt.

## Run it

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
copy .env.example .env      # then put your Groq API key in .env (get one at console.groq.com)
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open http://localhost:8501.

Quick test without the UI:

```powershell
.\.venv\Scripts\python.exe test_chains.py samples\workflow_update.txt
```

To use a faster model, set `GROQ_MODEL=openai/gpt-oss-20b` in `.env`.
