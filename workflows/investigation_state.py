import json

from typing import TypedDict


class Evidence(TypedDict):

    id: str
    source: str
    type: str
    payload: dict | str


class InvestigationState(TypedDict):

    incident_id: str
    question: str
    status: str
    plan: list[str]
    evidence: list[Evidence]
    agent_results: dict[str, dict | str]
    trace: list[dict]
    errors: list[str]
    report: str
    approval_required: bool


def create_investigation_state(
    incident_id: str,
    question: str
) -> InvestigationState:

    if not incident_id.strip():
        raise ValueError("Incident ID is required")

    if not question.strip():
        raise ValueError("Investigation question is required")

    return {
        "incident_id": incident_id,
        "question": question,
        "status": "pending",
        "plan": [],
        "evidence": [],
        "agent_results": {},
        "trace": [],
        "errors": [],
        "report": "",
        "approval_required": False
    }


def merge_evidence(
    existing: list[Evidence],
    new_evidence: list[Evidence]
) -> list[Evidence]:

    merged = {
        item["id"]: item
        for item in existing
    }

    for item in new_evidence:
        merged[item["id"]] = item

    return list(merged.values())


def build_agent_context(
    state: InvestigationState,
    max_evidence: int = 6,
    max_chars: int = 12000
) -> dict:

    if max_evidence < 1:
        raise ValueError("Invalid evidence limit")

    if max_chars < 256:
        raise ValueError("Invalid context budget")

    context = {
        "incident_id": state["incident_id"],
        "question": state["question"],
        "status": state["status"],
        "plan": state["plan"],
        "evidence": [],
        "omitted_evidence": len(state["evidence"])
    }

    def serialized_length(value):
        return len(json.dumps(value, ensure_ascii=False))

    if serialized_length(context) > max_chars:
        raise ValueError("Base context exceeds budget")

    for item in reversed(state["evidence"]):

        if len(context["evidence"]) >= max_evidence:
            break

        candidate = {
            **context,
            "evidence": context["evidence"] + [item],
            "omitted_evidence": context["omitted_evidence"] - 1
        }

        if serialized_length(candidate) <= max_chars:
            context = candidate

    return context