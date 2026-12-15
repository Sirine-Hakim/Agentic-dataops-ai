import json
import anyio

from mcp import Client
from langchain_core.tools import tool
from langchain_core.messages import HumanMessage, AIMessage
from langchain_ollama import ChatOllama

from mcp_clients.sql_client import MCP_URL, extract_data
from workflows.sql_graph import build_sql_graph


MODEL_NAME = "qwen2.5:7b-instruct"


def create_mcp_tools(client):

    @tool
    async def get_database_schema() -> str:
        """Retrieve database tables, columns and relationships."""

        result = await client.call_tool(
            "get_database_schema",
            {}
        )

        return json.dumps(extract_data(result))

    @tool
    async def execute_sql(
        query: str,
        max_rows: int = 100
    ) -> str:
        """Execute a read-only SQL query and return its results."""

        result = await client.call_tool(
            "execute_sql",
            {
                "query": query,
                "max_rows": max_rows
            }
        )

        return json.dumps(extract_data(result))

    return [get_database_schema, execute_sql]


async def main():

    # Initialize local LLM
    model = ChatOllama(
        model=MODEL_NAME,
        temperature=0
    )

    question = input("Enter your question: ")

    # Connect to MCP server
    async with Client(MCP_URL) as client:

        print("\nConnected to MCP server")

        # Create LangChain tools backed by MCP
        tools = create_mcp_tools(client)

        # Build LangGraph workflow
        agent = build_sql_graph(model, tools)

        # Run agent
        result = await agent.ainvoke(
            {
                "messages": [
                    HumanMessage(content=question)
                ]
            },
            config={"recursion_limit": 12}
        )

        # Display tool execution trace
        print("\nTool execution trace:")

        for message in result["messages"]:

            if isinstance(message, AIMessage):

                for call in message.tool_calls:

                    print(f"\nTool: {call['name']}")
                    print(f"Arguments: {call['args']}")

        # Display final answer
        print("\nFinal answer:")
        print(result["messages"][-1].content)


if __name__ == "__main__":
    anyio.run(main)