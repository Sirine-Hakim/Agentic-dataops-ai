import json
import uuid
import pytest
import chromadb

from mcp import Client
from langchain_core.messages import (
    HumanMessage,
    AIMessage,
    ToolMessage
)

from rag import vector_store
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
def indexed_collection(monkeypatch, tmp_path):

    runbooks = tmp_path / "knowledge_base" / "runbooks"
    runbooks.mkdir(parents=True)

    (runbooks / "payments.md").write_text(
        "Verify source payment records.",
        encoding="utf-8"
    )

    logs = tmp_path / "data" / "logs"
    logs.mkdir(parents=True)

    entries = [
        {"message": "Payment ingestion started"},
        {"message": "Payment batch timeout. 30 records were not ingested."}
    ]

    (logs / "INC001.jsonl").write_text(
        "\n".join(json.dumps(entry) for entry in entries),
        encoding="utf-8"
    )

    evaluation = tmp_path / "data" / "evaluation"
    evaluation.mkdir(parents=True)

    (evaluation / "INC001.json").write_text(
        '{"secret": "evaluation only"}',
        encoding="utf-8"
    )

    client = chromadb.EphemeralClient()

    name = f"test_rag_{uuid.uuid4().hex}"

    collection = client.create_collection(
        name=name,
        embedding_function=None
    )

    def fake_embeddings(texts, prefix):
        return [
            [1.0, 0.0] if "timeout" in text.lower()
            else [0.0, 1.0]
            for text in texts
        ]

    monkeypatch.setattr(
        vector_store, "BASE_DIR", tmp_path
    )

    monkeypatch.setattr(
        vector_store, "get_collection",
        lambda: collection
    )

    monkeypatch.setattr(
        vector_store, "generate_embeddings",
        fake_embeddings
    )

    vector_store.index_documents()

    yield collection

    client.delete_collection(name)


def test_document_indexing(indexed_collection):

    assert indexed_collection.count() == 3

    vector_store.index_documents()

    assert indexed_collection.count() == 3

    ids = indexed_collection.get()["ids"]

    assert "INC001-log-2" in ids
    assert not any("evaluation" in doc_id for doc_id in ids)


def test_semantic_retrieval(indexed_collection):

    results = vector_store.search_documents(
        "Payment timeout",
        top_k=1
    )

    assert len(results) == 1
    assert results[0]["id"] == "INC001-log-2"
    assert "timeout" in results[0]["content"]


@pytest.mark.anyio
async def test_rag_mcp_server(indexed_collection):

    async with Client(mcp) as client:

        response = await client.call_tool(
            "search_incident_documents",
            {
                "query": "Payment timeout",
                "top_k": 1
            }
        )

        result = extract_data(response)

        assert result["incident_id"] == "INC001"

        assert result["results"][0]["id"] == "INC001-log-2"


@pytest.mark.anyio
async def test_rag_agent_workflow(indexed_collection):

    async with Client(mcp) as client:

        tools = create_rag_tools(client)

        model = ScriptedModel([
            AIMessage(
                content="",
                tool_calls=[
                    {
                        "name": "search_incident_documents",
                        "args": {
                            "query": "Payment timeout",
                            "top_k": 1
                        },
                        "id": "call_1",
                        "type": "tool_call"
                    }
                ]
            ),
            AIMessage(
                content="Payment batch timeout. Evidence: INC001-log-2"
            )
        ])

        graph = build_sql_graph(
            model,
            tools,
            system_prompt="Investigate data incidents."
        )

        result = await graph.ainvoke({
            "messages": [
                HumanMessage(
                    content="Investigate INC001."
                )
            ]
        })

        tool_messages = [
            message
            for message in result["messages"]
            if isinstance(message, ToolMessage)
        ]

        assert len(tool_messages) == 1

        evidence = json.loads(tool_messages[0].content)

        assert evidence["results"][0]["id"] == "INC001-log-2"

        assert "INC001-log-2" in result["messages"][-1].content