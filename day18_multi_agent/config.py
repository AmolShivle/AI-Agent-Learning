
import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

# Load environment variables from project root
load_dotenv()

# Validate OpenAI API key
if not os.getenv("OPENAI_API_KEY"):
    raise ValueError(
        "OPENAI_API_KEY is missing. Check your .env file."
    )

# Shared LLM configuration
llm = ChatOpenAI(
    model="gpt-5.5",
    temperature=0
)

print("LLM configuration loaded successfully!")
