import json
import pytest

from langchain_core.messages import AIMessage

from agents.supervisor_agent import (
    DEFAULT_PLAN,
    validate_plan
)

from workflows import investigation_graph

from workflows.investigation_state import (
    create_investigation_state,
    merge_evidence
)


@pytest.fixture
def anyio_backend():
    return "asyncio"


class PlannerModel:

    async def ainvoke(self, messages):

        return AIMessage(
            content=json.dumps(DEFAULT_PLAN)
        )


def test_valid_supervisor_plan():

    plan = [
        "data_quality_agent",
        "sql_agent",
        "rag_agent"
    ]

    assert validate_plan(json.dumps(plan)) == plan


def test_invalid_supervisor_plan():

    assert validate_plan(
        '["unknown_agent"]'
    ) == DEFAULT_PLAN

    assert validate_plan(
        "Invalid JSON"
    ) == DEFAULT_PLAN

    assert validate_plan(
        '["rag_agent", "sql_agent", "data_quality_agent"]'
    ) == DEFAULT_PLAN


async def fake_worker(model, state, agent_name):

    evidence = {
        "id": f"{agent_name}-evidence",
        "source": agent_name,
        "type": "tool_result",
        "payload": {
            "status": "success"
        }
    }

    return {
        "status": "running",

        "evidence": merge_evidence(
            state["evidence"],
            [evidence]
        ),

        "agent_results": {
            **state["agent_results"],
            agent_name: {
                "answer": "Investigation completed",
                "evidence_count": 1
            }
        },

        "trace": state["trace"] + [
            {
                "agent": agent_name,
                "event": "completed"
            }
        ]
    }


@pytest.mark.anyio
async def test_multi_agent_workflow(monkeypatch):

    executed_agents = []

    async def tracked_worker(model, state, agent_name):

        assert len(state["evidence"]) == len(executed_agents)

        executed_agents.append(agent_name)

        return await fake_worker(
            model,
            state,
            agent_name
        )

    monkeypatch.setattr(
        investigation_graph,
        "execute_worker",
        tracked_worker
    )

    graph = investigation_graph.build_investigation_graph(
        PlannerModel()
    )

    state = create_investigation_state(
        "INC001",
        "Investigate the incident."
    )

    result = await graph.ainvoke(state)

    assert result["status"] == "investigated"

    assert executed_agents == DEFAULT_PLAN

    assert len(result["agent_results"]) == 3

    assert len(result["evidence"]) == 3

    assert result["errors"] == []


@pytest.mark.anyio
async def test_workflow_handles_agent_failure(monkeypatch):

    async def failing_worker(model, state, agent_name):

        if agent_name == "data_quality_agent":
            raise RuntimeError("Simulated agent failure")

        return await fake_worker(
            model,
            state,
            agent_name
        )

    monkeypatch.setattr(
        investigation_graph,
        "execute_worker",
        failing_worker
    )

    graph = investigation_graph.build_investigation_graph(
        PlannerModel()
    )

    state = create_investigation_state(
        "INC001",
        "Investigate the incident."
    )

    result = await graph.ainvoke(state)

    assert result["status"] == "failed"

    assert len(result["errors"]) == 1

    assert "sql_agent" in result["agent_results"]

    assert "rag_agent" not in result["agent_results"]
