import os
from pathlib import Path

from dotenv import load_dotenv

from langchain.agents import create_agent
from langchain.tools import tool
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_core.messages import HumanMessage
from langgraph.checkpoint.memory import InMemorySaver


# --------------------------------------------------
# 1. LOAD ENVIRONMENT VARIABLES
# --------------------------------------------------

load_dotenv()

if not os.getenv("OPENAI_API_KEY"):
    raise ValueError(
        "OPENAI_API_KEY not found. Check your .env file."
    )


# --------------------------------------------------
# 2. CONFIGURATION
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
KNOWLEDGE_DIR = BASE_DIR / "knowledge_base"
CHROMA_DIR = BASE_DIR / "chroma_db"

MODEL_NAME = "gpt-5.5"
EMBEDDING_MODEL = "text-embedding-3-small"

KNOWLEDGE_DIR.mkdir(exist_ok=True)
CHROMA_DIR.mkdir(exist_ok=True)


# --------------------------------------------------
# 3. INITIALIZE EMBEDDINGS AND VECTOR DATABASE
# --------------------------------------------------

embeddings = OpenAIEmbeddings(
    model=EMBEDDING_MODEL
)

vector_store = Chroma(
    collection_name="day14_production_rag3",
    embedding_function=embeddings,
    persist_directory=str(CHROMA_DIR)
)


# --------------------------------------------------
# 4. LOAD AND INDEX KNOWLEDGE BASE
# --------------------------------------------------

def load_documents():

    documents = []

    for file_path in KNOWLEDGE_DIR.glob("*.txt"):

        content = file_path.read_text(
            encoding="utf-8"
        ).strip()

        if not content:
            continue

        documents.append(
            Document(
                page_content=content,
                metadata={
                    "source": file_path.name,
                    "category": file_path.stem
                }
            )
        )

    return documents


def build_vector_index():

    existing_count = vector_store._collection.count()

    if existing_count > 0:
        print(
            f"Existing vector index found: "
            f"{existing_count} documents"
        )
        return

    documents = load_documents()

    if not documents:
        raise ValueError(
            "No .txt files found in knowledge_base folder."
        )

    vector_store.add_documents(documents)

    print(
        f"Indexed {len(documents)} knowledge documents."
    )


build_vector_index()


# --------------------------------------------------
# 5. DEFINE RAG RETRIEVAL TOOL
# --------------------------------------------------

@tool
def search_knowledge_base(question: str) -> str:
    """
    Search the internal knowledge base for information
    about Databricks, Azure, Spark, and Data Engineering.
    Use this tool for technical knowledge questions.
    """

    results = vector_store.similarity_search(
        question,
        k=4
    )

    if not results:
        return "NO_RELEVANT_DOCUMENTS_FOUND"

    output = []

    for index, doc in enumerate(results, start=1):

        source = doc.metadata.get(
            "source",
            "Unknown"
        )

        output.append(
            f"Document {index}\n"
            f"Source: {source}\n"
            f"Content: {doc.page_content}"
        )

    return "\n\n".join(output)


# --------------------------------------------------
# 6. DEFINE DATA ENGINEERING UTILITY TOOLS
# --------------------------------------------------

@tool
def convert_gb_to_tb(gb: float) -> str:
    """
    Convert storage size from GB to TB using
    the binary convention: 1 TB = 1024 GB.
    """

    tb = gb / 1024

    return f"{gb} GB = {tb:.4f} TB"


@tool
def estimate_spark_partitions(data_size_gb: float) -> str:
    """
    Estimate an initial Spark partition count using
    approximately 128 MB per partition.
    This is a planning estimate, not a tuning rule.
    """

    partitions = max(
        1,
        round(data_size_gb * 1024 / 128)
    )

    return (
        f"Data size: {data_size_gb} GB\n"
        f"Estimated partitions: {partitions}\n"
        f"Assumption: approximately 128 MB per partition."
    )


@tool
def get_pipeline_status(pipeline_name: str) -> str:
    """
    Return mock pipeline status for demonstration.
    This tool does not connect to a real scheduler.
    """

    mock_status = {
        "customer_etl": "SUCCESS",
        "sales_etl": "FAILED",
        "product_etl": "RUNNING"
    }

    status = mock_status.get(
        pipeline_name.lower(),
        "UNKNOWN"
    )

    return (
        f"Pipeline: {pipeline_name}\n"
        f"Status: {status}"
    )

@tool
def get_table_row_count(table_name: str) -> str:
    """
    Return mock row count for demonstration.
    This tool does not connect to a real database.
    """

    mock_row_counts = {
        "customers": 150000,
        "sales": 2500000,
        "products": 50000
    }

    row_count = mock_row_counts.get(
        table_name.lower(),
        None
    )

    if row_count is None:
        return (
            f"Table: {table_name}\n"
            f"Row count: UNKNOWN"
        )

    return (
        f"Table: {table_name}\n"
        f"Row count: {row_count}"
    )

@tool
def get_current_datetime() -> str:
    """
    Return the current date and time in ASIA/Kolkata.
    """

    from datetime import datetime
    from zoneinfo import ZoneInfo

    current_time=datetime.now(ZoneInfo("Asia/Kolkata"))

    return (
        f"Current Asia/Kolkata date and time: {current_time.strftime('%Y-%m-%d %H:%M:%S')}"
    )


# --------------------------------------------------
# 7. INITIALIZE LLM
# --------------------------------------------------

llm = ChatOpenAI(
    model=MODEL_NAME,
    temperature=0
)


# --------------------------------------------------
# 8. REGISTER TOOLS
# --------------------------------------------------

tools = [
    search_knowledge_base,
    convert_gb_to_tb,
    estimate_spark_partitions,
    get_pipeline_status,
    get_table_row_count,
    get_current_datetime
]


# --------------------------------------------------
# 9. DEFINE AGENT INSTRUCTIONS
# --------------------------------------------------

SYSTEM_PROMPT = """
You are an expert Data Engineering AI Assistant.

Your responsibilities:

1. Answer technical questions using the
   search_knowledge_base tool.

2. Use utility tools when calculations or
   pipeline status checks are requested.

3. Do not invent information from the knowledge base.

4. If the knowledge base does not contain enough
   information, clearly say that the available
   documents do not provide sufficient information.

5. Mention the source filenames when answering
   knowledge-base questions.

6. Explain technical concepts clearly with examples.

7. Use previous conversation messages when they
   provide relevant context.

8. Never claim that a mock pipeline tool is connected
   to a real production system.

9. When the user asks for the current date,
   current time, or today's day, always use
    the get_current_datetime tool.
"""


# --------------------------------------------------
# 10. CREATE LANGGRAPH AGENT WITH MEMORY
# --------------------------------------------------

memory = InMemorySaver()

agent = create_agent(
    model=llm,
    tools=tools,
    system_prompt=SYSTEM_PROMPT,
    checkpointer=memory
)


# --------------------------------------------------
# 11. CHAT FUNCTION
# --------------------------------------------------

def chat(question: str, thread_id: str = "user_001"):

    response = agent.invoke(
        {
            "messages": [
                HumanMessage(content=question)
            ]
        },
        config={
            "configurable": {
                "thread_id": thread_id
            }
        }
    )

    final_message = response["messages"][-1]

    print("\n===== AI AGENT RESPONSE =====")
    print(final_message.content)

    return response


# --------------------------------------------------
# 12. INTERACTIVE CHAT
# --------------------------------------------------

if __name__ == "__main__":

    print("\n===================================")
    print(" DAY 14 - PRODUCTION RAG AI AGENT")
    print("===================================")

    print("Type 'exit' to stop the application.")

    conversation_id = "day14_session_001"

    while True:

        question = input("\nYou: ").strip()

        if question.lower() in ["exit", "quit"]:
            print("AI Agent stopped.")
            break

        if not question:
            continue

        try:
           chat(
                question="My project is Databricks. Remember this.",
                thread_id="session_001"
            )

        except Exception as error:
            print(
                f"\nAgent execution failed: {error}"
            )
