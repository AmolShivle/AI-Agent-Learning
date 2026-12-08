import os
from dotenv import load_dotenv
from typing import TypedDict

from langchain.agents import create_agent
from langchain_core.messages import HumanMessage
from langchain_openai import ChatOpenAI

from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver


# ----------------------------------
# 1. Load Environment Variables
# ----------------------------------
load_dotenv()

if not os.getenv("OPENAI_API_KEY"):
    raise ValueError(
        "OPENAI_API_KEY not found. Check your .env file."
    )

# ----------------------------------
# 2. Initialize the LLM
# ----------------------------------

llm = ChatOpenAI(
    model="gpt-5.5",
    temperature=0
)


# ----------------------------------
# 3. Define shared agent state
# ----------------------------------

class DataEngineeringState(TypedDict):
    user_query: str
    selected_agent: str
    specialist_result: str
    final_answer: str
    conversation_history: list[str]


# ----------------------------------
# 4. Data Quality Agent
# ----------------------------------

data_quality_agent = create_agent(
    model=llm,
    tools=[],
    system_prompt="""
    You are a Data Quality Specialist.

    Your responsibilities:
    - Identify missing values (NULLs).
    - Identify duplicate records.
    - Check invalid data.
    - Recommend data quality validations.
    - Provide practical Python and SQL examples.

    Give clear, structured answers.
    """
)


# ----------------------------------
# 5. SQL Agent
# ----------------------------------

sql_agent = create_agent(
    model=llm,
    tools=[],
    system_prompt="""
    You are a SQL Specialist.

    Your responsibilities:
    - Generate SQL queries.
    - Explain SQL queries.
    - Optimize SQL queries.
    - Work with joins, aggregations and window functions.
    - Provide practical data engineering examples.

    Always explain your SQL logic.
    """
)


# ----------------------------------
# 6. Spark Optimization Agent
# ----------------------------------

spark_agent = create_agent(
    model=llm,
    tools=[],
    system_prompt="""
    You are an Apache Spark and PySpark Specialist.

    Your responsibilities:
    - Optimize Spark jobs.
    - Explain partitions and shuffle operations.
    - Recommend caching and broadcasting strategies.
    - Troubleshoot Spark performance issues.
    - Provide practical PySpark code.

    Give production-oriented recommendations.
    """
)


# ----------------------------------
# 7. RAG Agent
# ----------------------------------

rag_agent = create_agent(
    model=llm,
    tools=[],
    system_prompt="""
    You are a Retrieval-Augmented Generation Specialist.

    Your responsibilities:
    - Explain RAG architecture.
    - Explain embeddings and vector databases.
    - Explain LangChain and LangGraph.
    - Explain Databricks Unity Catalog.
    - Answer questions about data engineering concepts.

    Be technically accurate.
    If no knowledge-base retrieval tool is available,
    clearly state when an answer is based on general
    knowledge rather than retrieved documents.
    """
)



# ----------------------------------
# 8. Test Specialist Agents
# ----------------------------------

def test_specialist_agents():

    print("\n========== DATA QUALITY AGENT ==========")

    response = data_quality_agent.invoke({
        "messages": [
            HumanMessage(
                content="How do I identify NULL values and duplicate records in a customers table?"
            )
        ]
    })

    print(response["messages"][-1].content)


    print("\n========== SQL AGENT ==========")

    response = sql_agent.invoke({
        "messages": [
            HumanMessage(
                content="Write a SQL query to join customers and orders tables."
            )
        ]
    })

    print(response["messages"][-1].content)


    print("\n========== SPARK AGENT ==========")

    response = spark_agent.invoke({
        "messages": [
            HumanMessage(
                content="How can I optimize a PySpark job suffering from shuffle overhead?"
            )
        ]
    })

    print(response["messages"][-1].content)


    print("\n========== RAG AGENT ==========")

    response = rag_agent.invoke({
        "messages": [
            HumanMessage(
                content="Explain Databricks Unity Catalog and its three-level namespace."
            )
        ]
    })

    print(response["messages"][-1].content)




# ----------------------------------
# 9. Supervisor Agent
# ----------------------------------

supervisor_agent = create_agent(
    model=llm,
    tools=[],
    system_prompt="""
    You are the Supervisor Agent of a
    Data Engineering Assistant.

    Your responsibility is to analyze the user's
    question and select the correct specialist.

    Available specialists:

    1. data_quality
       Use for NULL checks, duplicate records,
       data validation and data quality issues.

    2. sql
       Use for SQL queries, joins, aggregations,
       query optimization and SQL explanations.

    3. spark
       Use for PySpark, Spark performance,
       partitions, shuffles and caching.

    4. rag
       Use for RAG, embeddings, vector databases,
       LangChain, LangGraph, Databricks Unity Catalog
       and general data engineering concepts.

    IMPORTANT:
    - Select exactly one specialist.
    - Return only the specialist identifier.
    - Do not answer the user's technical question.
    - Do not include any additional explanation.

    Valid outputs:
    data_quality
    sql
    spark
    rag
    """
)


# ----------------------------------
# 10. Supervisor Routing Function
# ----------------------------------
def route_to_specialist(user_query: str) -> str:
    response = supervisor_agent.invoke({
        "messages": [
            HumanMessage(content=user_query)
        ]
    })

    decision = response["messages"][-1].content.strip().lower()

    valid_agents = ["data_quality", "sql", "spark", "rag"]
    
    # Validate Supervisor's decision
    for agent_name in valid_agents:  
        if agent_name in decision:
            print(f"Supervisor selected: {agent_name}")
            return agent_name


    raise ValueError(
        f"Supervisor returned an invalid agent selection: {decision}. "
        f"Valid options are: {valid_agents}"
    )    



# ----------------------------------
# Conversation Memory Helper
# ----------------------------------

def invoke_specialist(agent, state):

    history = state.get("conversation_history", [])

    previous_context = "\n".join(history[-6:])

    prompt = f"""
    Previous conversation:
    {previous_context if previous_context else "No previous conversation."}

    Current user question:
    {state["user_query"]}

    Answer the current question using relevant
    previous conversation context when appropriate.
    """

    response = agent.invoke({
        "messages": [
            HumanMessage(content=prompt)
        ]
    })

    result = response["messages"][-1].content

    updated_history = history + [
        f"User: {state['user_query']}",
        f"Assistant: {result}"
    ]

    return {
        "specialist_result": result,
        "final_answer": result,
        "conversation_history": updated_history
    }


# ----------------------------------
# 11. Test Supervisor Routing
# ----------------------------------

def test_supervisor():

    test_questions = [
        "Find NULL values in my customers table",
        "Write a SQL query to join customers and orders",
        "How can I optimize Spark shuffle operations?",
        "Explain Databricks Unity Catalog"
    ]

    for question in test_questions:

        print("\nUser Question:", question)

        selected_agent = route_to_specialist(question)

        print("Selected Agent:", selected_agent)



# ----------------------------------
# 12. Supervisor Graph Node
# ----------------------------------

def supervisor_node(state: DataEngineeringState):

    print("\n[Supervisor] Analyzing user request...")

    selected_agent = route_to_specialist(
        state["user_query"]
    )

    return {
        "selected_agent": selected_agent
    }



# ----------------------------------
# 13. Specialist Graph Nodes
# ----------------------------------

def data_quality_node(state: DataEngineeringState):

    print("\n[Data Quality Agent] Working...")

    return invoke_specialist(
        data_quality_agent, state
    )


def sql_node(state: DataEngineeringState):

    print("\n[SQL Agent] Working...")

    return invoke_specialist(
        sql_agent, state
    )


def spark_node(state: DataEngineeringState):

    print("\n[Spark Agent] Working...")

    return invoke_specialist(
        spark_agent, state
    )


def rag_node(state: DataEngineeringState):

    print("\n[RAG Agent] Working...")

    return invoke_specialist(
        rag_agent, state
    )

# ----------------------------------
# 14. Conditional Routing
# ----------------------------------

def route_next(state: DataEngineeringState):

    return state["selected_agent"]


# ----------------------------------
# 15. Build Multi-Agent Graph
# ----------------------------------

memory = InMemorySaver()


def build_multi_agent_graph():

    workflow = StateGraph(DataEngineeringState)

    workflow.add_node("supervisor", supervisor_node)
    workflow.add_node("data_quality", data_quality_node)
    workflow.add_node("sql", sql_node)
    workflow.add_node("spark", spark_node)
    workflow.add_node("rag", rag_node)

    workflow.add_edge(START, "supervisor")

    workflow.add_conditional_edges(
        "supervisor",
        route_next,
        {
            "data_quality": "data_quality",
            "sql": "sql",
            "spark": "spark",
            "rag": "rag"
        }
    )

    workflow.add_edge("data_quality", END)
    workflow.add_edge("sql", END)
    workflow.add_edge("spark", END)
    workflow.add_edge("rag", END)

    app = workflow.compile(
        checkpointer=memory
    )

    return app

# ----------------------------------
# 16. Execute Multi-Agent Workflow
# ----------------------------------

# ----------------------------------
# 16. Execute Multi-Agent Workflow
# ----------------------------------

app = build_multi_agent_graph()


def run_multi_agent_assistant(
    user_query: str,
    thread_id: str
):

    initial_state = {
        "user_query": user_query,
        "selected_agent": "",
        "specialist_result": "",
        "final_answer": ""
    }

    try:

        result = app.invoke(
            initial_state,
            config={
                "configurable": {
                    "thread_id": thread_id
                }
            }
        )

        print("\n========== FINAL ANSWER ==========")

        print(result["final_answer"])

        return result

    except Exception as e:

        print("\nWorkflow Error:", str(e))

        return None



# ----------------------------------
# 17. Interactive Chat
# ----------------------------------

def interactive_chat():

    thread_id = "day15_session_001"

    print("\n======================================")
    print(" Multi-Agent Data Engineering Assistant")
    print("======================================")

    print("\nAvailable specialists:")
    print("1. Data Quality Agent")
    print("2. SQL Agent")
    print("3. Spark Optimization Agent")
    print("4. RAG Agent")

    print("\nType 'exit' to quit.")

    while True:

        question = input("\nYou: ").strip()

        if question.lower() in ["exit", "quit", "bye"]:
            print("\nAssistant: Goodbye!")
            break

        if not question:
            print("Please enter a question.")
            continue

        run_multi_agent_assistant(
            user_query=question,
            thread_id=thread_id
        )


# ----------------------------------
# Memory Isolation Test
# ----------------------------------

def test_memory_isolation():

    print("\n===== SESSION 001 =====")

    run_multi_agent_assistant(
        "My project is Databricks. Remember this.",
        "session_001"
    )

    print("\n===== SESSION 002 =====")

    run_multi_agent_assistant(
        "My project is Azure Data Factory. Remember this.",
        "session_002"
    )

    print("\n===== VERIFY SESSION 001 =====")

    run_multi_agent_assistant(
        "Which platform did I mention for my project?",
        "session_001"
    )

    print("\n===== VERIFY SESSION 002 =====")

    run_multi_agent_assistant(
        "Which platform did I mention for my project?",
        "session_002"
    )


# ----------------------------------
# 17. Main entry point
# ----------------------------------

if __name__ == "__main__":
    print("Day 15 - Multi-Agent Data Engineering Assistant")
    # test_specialist_agents()
    # test_supervisor()
    # interactive_chat()
    test_memory_isolation()