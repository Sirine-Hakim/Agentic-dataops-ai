import json

from langchain_core.messages import (
    SystemMessage,
    HumanMessage
)


DEFAULT_PLAN = [
    "sql_agent",
    "data_quality_agent",
    "rag_agent"
]


SYSTEM_PROMPT = """
You are DataSentinel AI's Supervisor Agent.

Plan a complete data incident investigation using:

- sql_agent: inspect the clean reference database.
- data_quality_agent: detect anomalies in the incident dataset.
- rag_agent: investigate causes using logs and GraphRAG.

Return only a JSON array containing all three agent identifiers,
without duplicates.

The data_quality_agent must run before the rag_agent.

Do not perform remediation actions.
"""


def validate_plan(raw_plan):

    if not isinstance(raw_plan, str):
        return DEFAULT_PLAN.copy()

    text = raw_plan.strip()

    if text.startswith("```"):
        lines = text.splitlines()
        text = "\n".join(lines[1:-1])

    try:
        plan = json.loads(text)

        if not isinstance(plan, list):
            return DEFAULT_PLAN.copy()

        if not all(isinstance(item, str) for item in plan):
            return DEFAULT_PLAN.copy()

        if len(plan) != len(DEFAULT_PLAN):
            return DEFAULT_PLAN.copy()

        if set(plan) != set(DEFAULT_PLAN):
            return DEFAULT_PLAN.copy()

        if plan.index("data_quality_agent") > plan.index("rag_agent"):
            return DEFAULT_PLAN.copy()

        return plan

    except ValueError:
        return DEFAULT_PLAN.copy()


async def plan_investigation(model, state):

    response = await model.ainvoke([
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(
            content=(
                f"Incident: {state['incident_id']}\n"
                f"Question: {state['question']}"
            )
        )
    ])

    plan = validate_plan(response.content)

    return {
        "plan": plan,
        "status": "planned",
        "trace": state["trace"] + [
            {
                "agent": "supervisor_agent",
                "event": "plan_created",
                "plan": plan
            }
        ]
    }