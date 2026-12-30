import os
from functools import lru_cache

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

load_dotenv()


@lru_cache(maxsize=1)
def get_llm():
    if not os.getenv("OPENAI_API_KEY"):
        raise RuntimeError("OPENAI_API_KEY is missing from .env")
    return ChatOpenAI(model=os.getenv("OPENAI_LLM_MODEL", "gpt-6-luna"),
                      timeout=60, max_retries=2)