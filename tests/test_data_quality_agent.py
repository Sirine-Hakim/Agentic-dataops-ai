import json
import pytest

from mcp import Client
from langchain_core.messages import (
    HumanMessage,
    AIMessage,
    ToolMessage
)

from mcp_servers.data_quality_server import mcp
from mcp_clients.sql_client import extract_data
from agents.data_quality_agent import create_data_quality_tools
from workflows.sql_graph import build_sql_graph


@pytest.fixture
def anyio_backend():
    return "asyncio"


class ScriptedModel:

    def __init__(self, responses):
        self.responses = iter(responses)

    def bind_tools(self, tools):
        return self

    async def ainvoke(self, messages):
        return next(self.responses)


@pytest.mark.anyio
async def test_mcp_missing_payments():

    async with Client(mcp) as client:

        response = await client.call_tool(
            "detect_missing_payments",
            {
                "dataset_id": "INC001",
                "max_examples": 5
            }
        )

        result = extract_data(response)

        assert result["missing_count"] == 30
        assert result["missing_rate_percent"] == 0.3


@pytest.mark.anyio
async def test_clean_dataset():

    async with Client(mcp) as client:

        tools = create_data_quality_tools(client, "CLEAN")

        response = await tools[0].ainvoke({})
        result = json.loads(response)

        assert result["dataset_id"] == "CLEAN"
        assert result["missing_count"] == 0


@pytest.mark.anyio
async def test_payment_mismatches():

    async with Client(mcp) as client:

        tools = create_data_quality_tools(client, "INC001")

        response = await tools[1].ainvoke({})
        result = json.loads(response)

        assert result["dataset_id"] == "INC001"
        assert result["mismatch_count"] == 0


@pytest.mark.anyio
async def test_data_quality_agent_workflow():

    async with Client(mcp) as client:

        tools = create_data_quality_tools(client, "INC001")

        model = ScriptedModel([
            AIMessage(
                content="",
                tool_calls=[
                    {
                        "name": "detect_missing_payments",
                        "args": {},
                        "id": "call_1",
                        "type": "tool_call"
                    },
                    {
                        "name": "detect_payment_mismatches",
                        "args": {},
                        "id": "call_2",
                        "type": "tool_call"
                    }
                ]
            ),
            AIMessage(
                content="Investigation completed."
            )
        ])

        graph = build_sql_graph(
            model,
            tools,
            system_prompt="Investigate data quality."
        )

        result = await graph.ainvoke({
            "messages": [
                HumanMessage(content="Investigate INC001.")
            ]
        })

        tool_messages = [
            message
            for message in result["messages"]
            if isinstance(message, ToolMessage)
        ]

        assert len(tool_messages) == 2

        results = {
            message.name: json.loads(message.content)
            for message in tool_messages
        }

        assert results["detect_missing_payments"]["missing_count"] == 30
        assert results["detect_payment_mismatches"]["mismatch_count"] == 0
        assert result["messages"][-1].content == "Investigation completed."