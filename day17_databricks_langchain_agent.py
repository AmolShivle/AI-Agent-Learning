import os
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.tools import tool
from langchain_openai import ChatOpenAI

from day17_databricks_agent import (
        list_databricks_jobs, 
        get_databricks_job_details, 
        list_databricks_job_runs, 
        get_latest_job_status,)


#1. Load environment variables from .env file
load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

if not OPENAI_API_KEY:
    raise ValueError("OpenAI API key not found in environment variables.")


#2. Initialize the OpenAI LLM
llm = ChatOpenAI(
    model="gpt-5.5",
    temperature=0)

#3. Define the tools for the agent
@tool
def list_jobs_tool()-> str:
    """List all available Databricks jobs and their ID's"""

    result = list_databricks_jobs(limit=10)

    return str(result)

@tool
def get_job_details_tool(job_id: int) -> str:
    """Get configuration and details for a Databricks job using its job ID."""
    
    result = get_databricks_job_details(job_id)

    return str(result)

@tool
def get_job_runs_history_tool(job_id: int, limit: int = 5) -> str:
    """Get recent run history for a Databricks job."""
    
    result = list_databricks_job_runs(job_id=job_id, limit=limit)

    return str(result)


@tool
def get_latest_job_run_status_tool(job_id: int) -> str:
    """Get the latest run status for a Databricks job."""
    
    latest_run = get_latest_job_status(job_id)

    if latest_run:
        return str(latest_run)
    else:
        return "No runs found for this job."


#4. Create a langchain tool agent with the defined tools
tools = [list_jobs_tool, 
         get_job_details_tool, 
         get_job_runs_history_tool, 
         get_latest_job_run_status_tool
        ]

agent = create_agent(
    model=llm,
    tools=tools,
    system_prompt="""You are a Databricks job management assistant. 

    Help users monitor Databricks jobs and executions.

    Instructions:
    1. Use the available tools to retrieve real Databricks information.
    2. Never invent job IDs or execution statuses.
    3. If a job ID is missing, ask the user for it.
    4. Clearly explain job and run statuses.
    5. Summarize results in a simple and readable format.
    
    """
)

#5.Run the agent
def main():
    print("\n Welcome Day 17 Databricks LangChain Agent! \n")

    while True:
        user_input = input("Ask your Databricks Agent (type 'exit' to stop): ")

        if user_input.lower() in ["exit", "quit"]:
            print("Exiting the Databricks agent. Goodbye!")
            break

        try:
            response = agent.invoke(
                {"messages": [
                    {"role": "user", "content": user_input}
                ]}
            )
            print("\nAgent Response:\n", response["messages"][-1].content)
        except Exception as e:
            print("Error during agent execution:", str(e))



if __name__ == "__main__":
    main()