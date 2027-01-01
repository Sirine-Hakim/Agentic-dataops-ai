import json
import pytest

from langchain_core.messages import AIMessage

from agents.critic_agent import (
    verify_evidence,
    review_investigation
)

from agents.reporter_agent import generate_report
from agents.supervisor_agent import DEFAULT_PLAN

from workflows import investigation_graph

from workflows.investigation_state import (
    create_investigation_state,
    merge_evidence
)


@pytest.fixture
def anyio_backend():
    return "asyncio"


class ScriptedModel:

    def __init__(self, responses):
        self.responses = iter(responses)

    async def ainvoke(self, messages):

        return AIMessage(
            content=next(self.responses)
        )


def sample_state():

    state = create_investigation_state(
        "INC001",
        "Investigate missing payments."
    )

    state["evidence"] = [
        {
            "id": "missing-payments",
            "source": "detect_missing_payments",
            "type": "tool_result",
            "payload": {
                "dataset_id": "INC001",
                "total_orders": 10000,
                "missing_count": 30,
                "missing_amount_cents": 3859884
            }
        },
        {
            "id": "payment-mismatches",
            "source": "detect_payment_mismatches",
            "type": "tool_result",
            "payload": {
                "dataset_id": "INC001",
                "mismatch_count": 0
            }
        },
        {
            "id": "rag-evidence",
            "source": "search_incident_documents",
            "type": "tool_result",
            "payload": {
                "incident_id": "INC001",
                "results": [
                    {
                        "id": "INC001-log-2",
                        "metadata": {
                            "type": "etl_log",
                            "incident_id": "INC001"
                        },
                        "content": json.dumps({
                            "level": "ERROR",
                            "pipeline": "payments_ingestion",
                            "run_id": "RUN001",
                            "timestamp": "2026-11-21T02:01:00Z",
                            "message": "Payment batch timeout. 30 records were not ingested."
                        })
                    }
                ]
            }
        }
    ]

    return state


def test_critic_verifies_evidence():

    review = verify_evidence(sample_state())

    assert review["status"] == "supported"

    facts = review["verified_facts"]

    assert facts["missing_count"] == 30

    assert facts["missing_rate_percent"] == 0.3

    assert facts["timeout_evidence"]["log_id"] == "INC001-log-2"


def test_critic_detects_inconsistent_evidence():

    state = sample_state()

    state["evidence"][0]["payload"]["missing_count"] = 20

    review = verify_evidence(state)

    assert review["status"] == "needs_review"

    assert "timeout_evidence" not in review["verified_facts"]


def test_critic_detects_missing_evidence():

    state = create_investigation_state(
        "INC001",
        "Investigate the incident."
    )

    review = verify_evidence(state)

    assert review["status"] == "needs_review"

    assert len(review["issues"]) > 0


@pytest.mark.anyio
async def test_reporter_agent():

    model = ScriptedModel([
        "The technical cause remains unknown.",
        "Verify source records and request human approval."
    ])

    state = sample_state()

    review_update = await review_investigation(
        model,
        state
    )

    state.update(review_update)

    result = await generate_report(
        model,
        state
    )

    assert "Missing payments: 30" in result["report"]

    assert "INC001-log-2" in result["report"]

    assert "EUR 38,598.84" in result["report"]

    assert result["approval_required"] is True

    assert "No corrective action has been executed." in result["report"]


@pytest.mark.anyio
async def test_complete_six_agent_workflow(monkeypatch):

    evidence = sample_state()["evidence"]

    async def fake_worker(model, state, agent_name):

        if agent_name == "data_quality_agent":
            new_evidence = evidence[:2]

        elif agent_name == "rag_agent":
            new_evidence = evidence[2:]

        else:
            new_evidence = []

        return {
            "status": "running",
            "evidence": merge_evidence(
                state["evidence"],
                new_evidence
            ),
            "agent_results": {
                **state["agent_results"],
                agent_name: {
                    "answer": "Agent completed."
                }
            },
            "trace": state["trace"] + [
                {
                    "agent": agent_name,
                    "event": "completed"
                }
            ]
        }

    monkeypatch.setattr(
        investigation_graph,
        "execute_worker",
        fake_worker
    )

    model = ScriptedModel([
        json.dumps(DEFAULT_PLAN),
        "The timeout is supported by evidence.",
        "Request approval before recovery."
    ])

    graph = investigation_graph.build_investigation_graph(
        model,
        include_review=True
    )

    state = create_investigation_state(
        "INC001",
        "Complete incident investigation."
    )

    result = await graph.ainvoke(state)

    assert result["status"] == "reported"

    assert result["errors"] == []

    assert len(result["agent_results"]) == 5

    assert len(result["trace"]) == 6

    assert result["approval_required"] is True

    assert "Missing payments: 30" in result["report"]
