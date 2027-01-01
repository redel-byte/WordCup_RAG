import os

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from wordcup_rag.config.settings import PROJECT_ROOT


def create_llm():
    load_dotenv(PROJECT_ROOT / ".env")
    if not os.getenv("GROQ_API_KEY"):
        raise ValueError("Set GROQ_API_KEY in the project .env file or environment.")
    return ChatGroq(
        model=os.getenv("GROQ_MODEL", "openai/gpt-oss-20b"),
        temperature=0,
        timeout=30,
        max_retries=0,
        api_key=os.environ["GROQ_API_KEY"],
    )
