import json
import anyio
import time

from langchain_ollama import ChatOllama

from workflows.investigation_graph import (
    build_investigation_graph
)

from workflows.investigation_state import (
    create_investigation_state
)

from storage.investigation_store import (
    save_investigation,
    get_investigation
)


def summarize_execution(state, duration_seconds=None):

    trace = state["trace"]

    completed_agents = {
        event["agent"]
        for event in trace
        if event["event"] in [
            "completed",
            "plan_created"
        ]
    }

    return {
        "workflow_status": state["status"],

        "agents_executed": len(completed_agents),

        "agent_names": sorted(completed_agents),

        "evidence_count": len(state["evidence"]),

        "a2a_task_count": sum(
            event.get("transport") == "A2A"
            for event in trace
        ),

        "error_count": len(state["errors"]),

        "duration_seconds": (
            round(duration_seconds, 2)
            if duration_seconds is not None
            else None
        )
    }


async def run_investigation(
    question,
    incident_id="INC001",
    use_a2a=True,
    model=None,
    db_path=None
):

    if incident_id != "INC001":

        raise ValueError("Unsupported incident")

    if model is None:

        model = ChatOllama(
            model="qwen2.5:7b-instruct",
            temperature=0
        )

    state = create_investigation_state(
        incident_id,
        question
    )

    graph = build_investigation_graph(
        model,
        include_review=True,
        use_a2a=use_a2a
    )

    start = time.perf_counter()

    result = await graph.ainvoke(state)

    duration = time.perf_counter() - start

    result["execution_metrics"] = summarize_execution(
        result,
        duration
    )

    run_id = save_investigation(
        result,
        db_path
    )

    return get_investigation(
        run_id,
        db_path
    )


async def main():

    question = input("Investigation question: ")

    result = await run_investigation(
        question
    )

    print("\nInvestigation ID:")

    print(result["run_id"])

    print("\nExecution Metrics:")

    print(json.dumps(
        result["state"]["execution_metrics"],
        indent=2
    ))

    print("\nFinal Report:\n")

    print(result["state"]["report"])


if __name__ == "__main__":

    anyio.run(main)