import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

load_dotenv()
llm = ChatOpenAI(model=os.getenv("OPENAI_LLM_MODEL"))
print(llm.invoke("Reply with: connection works").content)