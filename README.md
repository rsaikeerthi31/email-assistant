# ✉️ Email Assistant

Paste, upload or pick an email, and the app:

- **summarizes it**: main purpose, urgency (High / Medium / Low) with a reason, and action items
- **drafts three replies**: professional, friendly, and short and concise, each with a copy button

It never sends anything. You copy the draft you like into your own email client.

Built with **LangChain**, **Groq** (`openai/gpt-oss-120b` by default) and **Streamlit**.

## Screenshots

**1. Provide the email.** Paste text, upload a `.txt` file, or choose one of the samples.

![Input screen with a sample email selected](screenshots/1-input.png)

**2. Read the summary and pick a reply.**

![Email summary and the professional reply draft](screenshots/2-summary-and-replies.png)

**3. Switch tabs to see the other tones.**

![Friendly reply draft](screenshots/3-friendly-reply.png)

## Setup

### Prerequisites

- **Python 3.10 or newer** (tested with 3.12). Check with `python --version`.
- **A Groq API key.** It's free: sign in at [console.groq.com](https://console.groq.com), open **API Keys**, and create one. It starts with `gsk_`.

### 1. Get the code

```bash
git clone https://github.com/rsaikeerthi31/email-assistant.git
cd email-assistant
```

### 2. Create a virtual environment and install the packages

Windows (PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

macOS / Linux:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

### 3. Add your API key

Copy the example settings file:

```powershell
copy .env.example .env      # Windows
```

```bash
cp .env.example .env        # macOS / Linux
```

Open `.env` and replace `your-key-here` with your Groq key:

```
GROQ_API_KEY=gsk_your_key_here
GROQ_MODEL=openai/gpt-oss-120b
```

`.env` is listed in `.gitignore`, so your key is never committed. Don't share it.

### 4. Run the app

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py      # Windows
```

```bash
.venv/bin/python -m streamlit run app.py                # macOS / Linux
```

Open **http://localhost:8501** in your browser. Stop the app with `Ctrl+C` in the terminal.

### Quick test without the UI

This runs one email through the chains and prints the summary and replies:

```powershell
.\.venv\Scripts\python.exe test_chains.py samples\workflow_update.txt
```

## Configuration

| Setting in `.env` | Default | What it does |
|---|---|---|
| `GROQ_API_KEY` | *(required)* | Your Groq API key |
| `GROQ_MODEL` | `openai/gpt-oss-120b` | Model used for both chains. Try `openai/gpt-oss-20b` for faster runs. |

Groq's model list changes over time. To see which models your key can use:

```powershell
.\.venv\Scripts\python.exe -c "from dotenv import load_dotenv; load_dotenv(); from groq import Groq; print([m.id for m in Groq().models.list().data])"
```

## How it works

The logic lives in `chains.py` and uses three LangChain chains:

| Chain | Pipeline | Output |
|---|---|---|
| 1. Summary | `summary_prompt \| model \| StrOutputParser()` | markdown summary |
| 2. Reply | `reply_prompt \| model \| JsonOutputParser()` | `{professional, friendly, concise}` |
| 3. Combined | `RunnablePassthrough.assign(summary=…) \| RunnablePassthrough.assign(replies=…)` | email + summary + replies |

The combined chain writes the summary first and passes it into the reply prompt, so the drafts answer the action items.

## Project structure

```
email-assistant/
├── app.py              # Streamlit UI
├── chains.py           # LangChain prompts, model and chains
├── test_chains.py      # command-line test of the chains
├── requirements.txt
├── .env.example        # template for your .env
├── samples/            # example emails
└── screenshots/        # images used in this README
```

## Troubleshooting

| Problem | Fix |
|---|---|
| Page says **"GROQ_API_KEY is not set"** | Create `.env` (step 3), save it, then stop and restart the app. |
| **"The API key was rejected"** | Check the key in `.env` for typos, or create a new key at console.groq.com. |
| **`model_not_found` / 404 error** | Groq retired that model. Pick one from the model list (see Configuration) and set `GROQ_MODEL` in `.env`. |
| **"No Python at …"** or `.venv` errors | The `.venv` folder was copied from another computer. Delete it and redo step 2. |
| **`UnicodeEncodeError`** in the terminal | Use the latest `test_chains.py`, which prints UTF-8. |
