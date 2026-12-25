import json
import anyio

from mcp import Client
from langchain_core.tools import tool
from langchain_core.messages import HumanMessage, AIMessage
from langchain_ollama import ChatOllama

from mcp_clients.sql_client import extract_data
from workflows.sql_graph import build_sql_graph


MCP_URL = "http://127.0.0.1:8002/mcp"
MODEL_NAME = "qwen2.5:7b-instruct"


SYSTEM_PROMPT = """
You are DataSentinel AI's Data Quality Agent.

Your responsibilities:
- Detect missing payment records.
- Identify financial inconsistencies.
- Analyze data quality.
- Report anomalies using verified tool results.

Rules:
- Always use tools to investigate data quality.
- Use both detection tools for a complete investigation.
- Never invent anomaly counts or financial amounts.
- Monetary values are stored in cents.
- Convert cents to euros when reporting amounts.
- Do not invent a root cause without supporting evidence.
- Answer in the user's language.
"""


def create_data_quality_tools(client, dataset_id):

    @tool
    async def detect_missing_payments() -> str:
        """Detect missing payments in the selected dataset."""

        result = await client.call_tool(
            "detect_missing_payments",
            {
                "dataset_id": dataset_id,
                "max_examples": 5
            }
        )

        return json.dumps(extract_data(result))

    @tool
    async def detect_payment_mismatches() -> str:
        """Detect financial inconsistencies in the selected dataset."""

        result = await client.call_tool(
            "detect_payment_mismatches",
            {"dataset_id": dataset_id}
        )

        return json.dumps(extract_data(result))

    return [
        detect_missing_payments,
        detect_payment_mismatches
    ]


async def main():

    model = ChatOllama(
        model=MODEL_NAME,
        temperature=0
    )

    dataset_id = input(
        "Dataset (CLEAN or INC001): "
    ).strip().upper()

    if dataset_id not in {"CLEAN", "INC001"}:
        raise ValueError("Invalid dataset identifier")

    question = input("Enter your question: ")

    async with Client(MCP_URL) as client:

        print("\nConnected to Data Quality MCP Server")

        tools = create_data_quality_tools(
            client, dataset_id
        )

        agent = build_sql_graph(
            model,
            tools,
            system_prompt=SYSTEM_PROMPT
        )

        result = await agent.ainvoke(
            {"messages": [HumanMessage(content=question)]},
            config={"recursion_limit": 12}
        )

        print("\nTool execution trace:")

        for message in result["messages"]:
            if isinstance(message, AIMessage):
                for call in message.tool_calls:
                    print(f"Tool: {call['name']}")
                    print(f"Arguments: {call['args']}")

        print("\nFinal investigation report:")
        print(result["messages"][-1].content)


if __name__ == "__main__":
    anyio.run(main)