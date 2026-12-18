import os

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

load_dotenv()

DATABRICKS_HOST = os.getenv("DATABRICKS_HOST")
DATABRICKS_TOKEN = os.getenv("DATABRICKS_TOKEN")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

if not DATABRICKS_HOST:
    raise ValueError("DATABRICKS_HOST is missing in .env")

if not DATABRICKS_TOKEN:
    raise ValueError("DATABRICKS_TOKEN is missing in .env")

if not OPENAI_API_KEY:
    raise ValueError("OPENAI_API_KEY is missing in .env")

llm = ChatOpenAI(
    model="gpt-5.5",
    temperature=0
)
