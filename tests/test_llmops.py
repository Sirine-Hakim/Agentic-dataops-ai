import pytest

from evaluation.evaluate_investigation import (
    evaluate_investigation
)

from services import investigation_service

from workflows.investigation_state import (
    create_investigation_state
)


def sample_evaluation():

    state = create_investigation_state(
        "INC001",
        "Investigate the incident."
    )

    state["status"] = "reported"

    state["report"] = "Investigation completed."

    state["evidence"] = [
        {
            "id": "quality-result",
            "source": "detect_missing_payments",
            "type": "tool_result",
            "payload": {
                "dataset_id": "INC001",
                "sample_orders": [
                    {"order_id": 187}
                ]
            }
        }
    ]

    state["agent_results"] = {
        "critic_agent": {
            "review": {
                "verified_facts": {
                    "missing_count": 30,
                    "missing_amount_cents": 3859884,
                    "timeout_evidence": {
                        "message": "Payment batch timeout.",
                        "missing_records": 30
                    }
                }
            }
        }
    }

    ground_truth = {
        "incident_id": "INC001",
        "expected_missing_payments": 30,
        "missing_amount_cents": 3859884,
        "affected_order_ids": [187, 232, 430],
        "expected_root_cause": "ETL payment batch timeout"
    }

    return state, ground_truth


def test_successful_evaluation():

    state, ground_truth = sample_evaluation()

    result = evaluate_investigation(
        state,
        ground_truth
    )

    assert result["passed_checks"] == 5

    assert result["evaluation_score_percent"] == 100

    assert result["sample_precision"] == 1.0


def test_incorrect_anomaly_count():

    state, ground_truth = sample_evaluation()

    facts = state["agent_results"]["critic_agent"]["review"]["verified_facts"]

    facts["missing_count"] = 20

    result = evaluate_investigation(
        state,
        ground_truth
    )

    assert result["checks"]["missing_count_match"] is False

    assert result["evaluation_score_percent"] < 100


def test_missing_causal_evidence():

    state, ground_truth = sample_evaluation()

    facts = state["agent_results"]["critic_agent"]["review"]["verified_facts"]

    facts.pop("timeout_evidence")

    result = evaluate_investigation(
        state,
        ground_truth
    )

    assert result["checks"]["immediate_cause_match"] is False


def test_execution_metrics():

    state, _ = sample_evaluation()

    state["trace"] = [
        {
            "agent": "supervisor_agent",
            "event": "plan_created"
        },
        {
            "agent": "data_quality_agent",
            "event": "completed",
            "transport": "A2A"
        }
    ]

    metrics = investigation_service.summarize_execution(
        state,
        duration_seconds=10.25
    )

    assert metrics["agents_executed"] == 2

    assert metrics["a2a_task_count"] == 1

    assert metrics["duration_seconds"] == 10.25

    assert metrics["error_count"] == 0


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.mark.anyio
async def test_service_persists_metrics(
    monkeypatch,
    tmp_path
):

    class FakeGraph:

        async def ainvoke(self, state):

            return {
                **state,
                "status": "reported",
                "report": "Test report",
                "approval_required": True
            }

    monkeypatch.setattr(
        investigation_service,
        "build_investigation_graph",
        lambda *args, **kwargs: FakeGraph()
    )

    result = await investigation_service.run_investigation(
        question="Test investigation",
        model=object(),
        db_path=tmp_path / "test.db"
    )

    assert result["workflow_status"] == "reported"

    assert result["approval_status"] == "pending"

    assert "execution_metrics" in result["state"]

    assert result["state"]["execution_metrics"]["duration_seconds"] >= 0
