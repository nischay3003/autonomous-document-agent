import os

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

load_dotenv()


OPENROUTER_API_KEY = os.getenv("OPEN_ROUTER_API_KEY")


if not OPENROUTER_API_KEY:
    raise ValueError(
        "OPEN_ROUTER_API_KEY is missing. "
        "Add it to your .env file."
    )


llm = ChatOpenAI(
    model="nvidia/nemotron-3-super-120b-a12b:free",
    api_key=OPENROUTER_API_KEY,
    base_url="https://openrouter.ai/api/v1",
    temperature=0.3,
    stream=False,
)