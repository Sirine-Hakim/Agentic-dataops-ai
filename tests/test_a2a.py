import json
import pytest
import httpx

from a2a_bridge import quality_client

from workflows.investigation_state import (
    create_investigation_state
)


@pytest.fixture
def anyio_backend():
    return "asyncio"


def install_mock_transport(monkeypatch, task_status):

    payload = {
        "incident_id": "INC001",
        "agent_result": {
            "answer": "30 missing payments detected."
        },
        "evidence": []
    }

    def handler(request):

        if request.method == "GET":

            return httpx.Response(
                200,
                json={
                    "name": "Data Quality Agent",
                    "supportedInterfaces": [
                        {
                            "url": "http://127.0.0.1:9002/",
                            "protocolBinding": "JSONRPC",
                            "protocolVersion": "1.0"
                        }
                    ]
                }
            )

        body = json.loads(request.content)

        assert body["method"] == "SendMessage"

        return httpx.Response(
            200,
            json={
                "jsonrpc": "2.0",
                "id": body["id"],
                "result": {
                    "task": {
                        "id": "test-task-001",
                        "status": {
                            "state": task_status
                        },
                        "artifacts": [
                            {
                                "parts": [
                                    {
                                        "text": json.dumps(payload)
                                    }
                                ]
                            }
                        ]
                    }
                }
            }
        )

    original_client = httpx.AsyncClient

    def mock_client(*args, **kwargs):

        return original_client(
            *args,
            transport=httpx.MockTransport(handler),
            **kwargs
        )

    monkeypatch.setattr(
        quality_client.httpx,
        "AsyncClient",
        mock_client
    )


@pytest.mark.anyio
async def test_a2a_successful_task(monkeypatch):

    install_mock_transport(
        monkeypatch,
        "TASK_STATE_COMPLETED"
    )

    result = await quality_client.request_quality_investigation(
        "INC001",
        "Investigate missing payments."
    )

    assert result["task_id"] == "test-task-001"

    assert result["incident_id"] == "INC001"


@pytest.mark.anyio
async def test_a2a_failed_task(monkeypatch):

    install_mock_transport(
        monkeypatch,
        "TASK_STATE_FAILED"
    )

    with pytest.raises(RuntimeError):

        await quality_client.request_quality_investigation(
            "INC001",
            "Investigate missing payments."
        )


@pytest.mark.anyio
async def test_a2a_delegation(monkeypatch):

    async def fake_request(incident_id, question):

        return {
            "task_id": "test-task-002",
            "incident_id": incident_id,
            "agent_result": {
                "answer": "Investigation completed."
            },
            "evidence": [
                {
                    "id": "a2a-evidence",
                    "source": "detect_missing_payments",
                    "type": "tool_result",
                    "payload": {
                        "missing_count": 30
                    }
                }
            ]
        }

    monkeypatch.setattr(
        quality_client,
        "request_quality_investigation",
        fake_request
    )

    state = create_investigation_state(
        "INC001",
        "Investigate the incident."
    )

    result = await quality_client.delegate_quality_agent(state)

    assert "data_quality_agent" in result["agent_results"]

    assert len(result["evidence"]) == 1

    assert result["trace"][-1]["transport"] == "A2A"

    assert result["trace"][-1]["task_id"] == "test-task-002"
