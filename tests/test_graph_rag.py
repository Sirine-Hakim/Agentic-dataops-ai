import json
import pytest

from mcp import Client
from langchain_core.messages import (
    AIMessage,
    HumanMessage,
    ToolMessage
)

from knowledge_graph import graph_store
from rag import graph_retriever
from mcp_servers.rag_server import mcp
from mcp_clients.sql_client import extract_data
from agents.rag_agent import create_rag_tools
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


@pytest.fixture
def graph_fixture(monkeypatch, tmp_path):

    logs = tmp_path / "data" / "logs"
    logs.mkdir(parents=True)

    entries = [
        {
            "timestamp": "2026-11-21T02:00:00Z",
            "pipeline": "payments_ingestion",
            "run_id": "RUN001",
            "level": "INFO",
            "message": "Payment batch ingestion started."
        },
        {
            "timestamp": "2026-11-21T02:01:00Z",
            "pipeline": "payments_ingestion",
            "run_id": "RUN001",
            "level": "ERROR",
            "message": "Payment batch timeout. 30 records were not ingested."
        }
    ]

    (logs / "INC001.jsonl").write_text(
        "\n".join(json.dumps(entry) for entry in entries),
        encoding="utf-8"
    )

    monkeypatch.setattr(
        graph_store, "BASE_DIR", tmp_path
    )

    def fake_search(query, top_k=3):

        return [
            {
                "id": "INC001-log-2",
                "content": "Payment batch timeout.",
                "metadata": {"type": "etl_log"},
                "distance": 0.1
            },
            {
                "id": "knowledge_base/runbooks/payments_ingestion.md",
                "content": "Verify source payment records.",
                "metadata": {"type": "runbook"},
                "distance": 0.2
            }
        ][:top_k]

    monkeypatch.setattr(
        graph_retriever,
        "search_documents",
        fake_search
    )

    return graph_store.build_knowledge_graph()


def test_knowledge_graph_creation(graph_fixture):

    assert graph_fixture.number_of_nodes() == 11

    assert graph_fixture.number_of_edges() == 11

    assert "INC001-log-2" in graph_fixture

    assert "table:payments" in graph_fixture

    assert graph_fixture.has_edge(
        "pipeline:payments_ingestion",
        "table:payments"
    )


def test_graph_traversal(graph_fixture):

    context = graph_store.get_graph_context(
        graph_fixture,
        seed_id="INC001-log-2",
        max_hops=3
    )

    node_ids = {
        node["id"]
        for node in context["nodes"]
    }

    assert "run:RUN001" in node_ids

    assert "pipeline:payments_ingestion" in node_ids

    assert "table:payments" in node_ids


def test_graph_rag_retrieval(graph_fixture):

    result = graph_retriever.graph_retrieval(
        query="Investigate the payment timeout.",
        top_k=2,
        max_hops=3
    )

    assert result["incident_id"] == "INC001"

    assert len(result["retrieved_documents"]) == 2

    nodes = result["graph_context"]["nodes"]

    node_ids = [node["id"] for node in nodes]

    assert "table:payments" in node_ids

    assert len(node_ids) == len(set(node_ids))

    assert len(
        result["graph_context"]["relationships"]
    ) > 0


@pytest.mark.anyio
async def test_graph_rag_mcp(graph_fixture):

    async with Client(mcp) as client:

        response = await client.call_tool(
            "search_graph_context",
            {
                "query": "Investigate INC001",
                "top_k": 2,
                "max_hops": 3
            }
        )

        result = extract_data(response)

        assert result["incident_id"] == "INC001"

        assert len(result["graph_context"]["nodes"]) > 0


@pytest.mark.anyio
async def test_graph_rag_agent(graph_fixture):

    async with Client(mcp) as client:

        tools = create_rag_tools(client)

        model = ScriptedModel([
            AIMessage(
                content="",
                tool_calls=[
                    {
                        "name": "search_graph_context",
                        "args": {
                            "query": "Investigate INC001",
                            "top_k": 2,
                            "max_hops": 3
                        },
                        "id": "call_graph_1",
                        "type": "tool_call"
                    }
                ]
            ),
            AIMessage(
                content="Payment ingestion failure investigated."
            )
        ])

        graph = build_sql_graph(
            model,
            tools,
            system_prompt="Investigate incident relationships."
        )

        result = await graph.ainvoke({
            "messages": [
                HumanMessage(content="Investigate INC001")
            ]
        })

        tool_messages = [
            message
            for message in result["messages"]
            if isinstance(message, ToolMessage)
        ]

        assert len(tool_messages) == 1

        evidence = json.loads(tool_messages[0].content)

        assert evidence["incident_id"] == "INC001"

        assert len(
            evidence["graph_context"]["relationships"]
        ) > 0