import json
import pytest

from mcp import Client
from langchain_core.messages import (
    AIMessage,
    HumanMessage,
    ToolMessage
)

from mcp_servers.sql_server import mcp
from agents.sql_agent import create_mcp_tools
from workflows.sql_graph import build_sql_graph


@pytest.fixture
def anyio_backend():
    return "asyncio"


class ScriptedModel:
    """Deterministic model for workflow testing."""

    def __init__(self, responses):
        self.responses = iter(responses)

    def bind_tools(self, tools):
        return self

    async def ainvoke(self, messages):
        return next(self.responses)


def tool_call(name, args, call_id):

    return AIMessage(
        content="",
        tool_calls=[
            {
                "name": name,
                "args": args,
                "id": call_id,
                "type": "tool_call"
            }
        ]
    )


@pytest.mark.anyio
async def test_agent_calls_mcp_tools():

    model = ScriptedModel([
        tool_call(
            "get_database_schema",
            {},
            "call_1"
        ),
        tool_call(
            "execute_sql",
            {"query": "SELECT COUNT(*) FROM orders"},
            "call_2"
        ),
        AIMessage(content="There are 10000 orders.")
    ])

    async with Client(mcp) as client:

        tools = create_mcp_tools(client)
        agent = build_sql_graph(model, tools)

        result = await agent.ainvoke({
            "messages": [
                HumanMessage(content="How many orders?")
            ]
        })

    tool_messages = [
        message for message in result["messages"]
        if isinstance(message, ToolMessage)
    ]

    assert len(tool_messages) == 2

    assert tool_messages[0].name == "get_database_schema"
    assert tool_messages[1].name == "execute_sql"

    sql_result = json.loads(tool_messages[1].content)

    assert sql_result["rows"] == [[10000]]


@pytest.mark.anyio
async def test_agent_finishes_without_tools():

    model = ScriptedModel([
        AIMessage(content="Hello!")
    ])

    async with Client(mcp) as client:

        agent = build_sql_graph(
            model,
            create_mcp_tools(client)
        )

        result = await agent.ainvoke({
            "messages": [
                HumanMessage(content="Hello")
            ]
        })

    assert result["messages"][-1].content == "Hello!"

    assert not any(
        isinstance(message, ToolMessage)
        for message in result["messages"]
    )


@pytest.mark.anyio
async def test_agent_recovers_after_tool_error():

    model = ScriptedModel([
        tool_call(
            "execute_sql",
            {
                "query":
                    "SELECT nonexistent_column FROM orders"
            },
            "call_1"
        ),
        tool_call(
            "execute_sql",
            {"query": "SELECT COUNT(*) FROM orders"},
            "call_2"
        ),
        AIMessage(content="There are 10000 orders.")
    ])

    async with Client(
        mcp,
        raise_exceptions=False
    ) as client:

        agent = build_sql_graph(
            model,
            create_mcp_tools(client)
        )

        result = await agent.ainvoke({
            "messages": [
                HumanMessage(content="How many orders?")
            ]
        })

    tool_messages = [
        message for message in result["messages"]
        if isinstance(message, ToolMessage)
    ]

    assert len(tool_messages) == 2

    assert tool_messages[0].status == "error"

    sql_result = json.loads(tool_messages[1].content)

    assert sql_result["rows"] == [[10000]]