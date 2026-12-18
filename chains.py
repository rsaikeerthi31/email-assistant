"""LangChain chains for the Email Assistant.

Chain 1 - summary_chain : email -> summary (markdown text)
Chain 2 - reply_chain   : email + summary -> {professional, friendly, concise}
Chain 3 - email_chain   : email -> {email, summary, replies}  (1 feeds into 2)
"""

import os

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.output_parsers import JsonOutputParser, StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough

load_dotenv()  # reads GROQ_API_KEY from .env

MODEL_NAME = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")

# The chat model shared by both chains.
# A low temperature keeps summaries consistent and the JSON replies well-formed.
model = ChatGroq(model=MODEL_NAME, max_tokens=4000, temperature=0.3)


# ---------------------------------------------------------------- Chain 1
summary_prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are an assistant that reads work emails and summarizes them "
            "clearly for a busy professional.",
        ),
        (
            "human",
            """Summarize the email below using exactly this markdown format:

**Main purpose:** <one or two sentences>

**Urgency:** <High | Medium | Low>

**Reason:** <why you chose that urgency, citing deadlines if any>

**Action items:**
- <action 1>
- <action 2>

If the email asks for nothing, write "- No action required".

Email:
\"\"\"
{email}
\"\"\"""",
        ),
    ]
)

summary_chain = summary_prompt | model | StrOutputParser()


# ---------------------------------------------------------------- Chain 2
reply_prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You draft email replies on behalf of the recipient. You never invent "
            "facts, dates or commitments that are not supported by the email.",
        ),
        (
            "human",
            """Original email:
\"\"\"
{email}
\"\"\"

Summary of the email:
{summary}

Write three reply drafts the recipient could send back:
- "professional": polite and formal, with a greeting and sign-off.
- "friendly": warm and conversational, with a greeting and sign-off.
- "concise": one or two sentences, no greeting needed.

Return ONLY a JSON object with the keys "professional", "friendly" and
"concise", each holding the reply text. Use \\n for line breaks inside the
text. No other text before or after the JSON.""",
        ),
    ]
)

reply_chain = reply_prompt | model | JsonOutputParser()


# ---------------------------------------------------------------- Chain 3
# Input: {"email": "..."}
# Step 1 adds "summary", step 2 uses email + summary to add "replies".
email_chain = RunnablePassthrough.assign(summary=summary_chain) | RunnablePassthrough.assign(
    replies=reply_chain
)


def process_email(email_text: str) -> dict:
    """Run the combined chain and return {email, summary, replies}."""
    return email_chain.invoke({"email": email_text})
