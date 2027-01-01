import json

from workflows.investigation_state import (
    create_investigation_state,
    merge_evidence,
    build_agent_context
)


def test_create_investigation_state():

    state = create_investigation_state(
        "INC001",
        "Investigate missing payments."
    )

    assert state["incident_id"] == "INC001"
    assert state["status"] == "pending"
    assert state["evidence"] == []
    assert state["agent_results"] == {}


def test_evidence_deduplication():

    evidence = {
        "id": "INC001-log-2",
        "source": "ETL logs",
        "type": "error",
        "payload": "Payment batch timeout."
    }

    result = merge_evidence(
        [evidence],
        [evidence]
    )

    assert len(result) == 1


def test_context_evidence_limit():

    state = create_investigation_state(
        "INC001",
        "Investigate missing payments."
    )

    state["evidence"] = [
        {
            "id": f"evidence-{i}",
            "source": "test",
            "type": "log",
            "payload": "Investigation evidence"
        }
        for i in range(10)
    ]

    context = build_agent_context(
        state,
        max_evidence=3
    )

    assert len(context["evidence"]) == 3
    assert context["omitted_evidence"] == 7


def test_context_budget():

    state = create_investigation_state(
        "INC001",
        "Investigate missing payments."
    )

    state["evidence"] = [
        {
            "id": "large-document",
            "source": "runbook",
            "type": "document",
            "payload": "A" * 10000
        },
        {
            "id": "small-document",
            "source": "ETL logs",
            "type": "log",
            "payload": "Payment batch timeout."
        }
    ]

    context = build_agent_context(
        state,
        max_chars=500
    )

    assert len(json.dumps(context, ensure_ascii=False)) <= 500

    assert len(context["evidence"]) == 1

    assert context["evidence"][0]["id"] == "small-document"

    assert context["omitted_evidence"] == 1