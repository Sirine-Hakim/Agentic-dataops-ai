import json

from langchain_core.messages import (
    SystemMessage,
    HumanMessage
)


async def generate_report(model, state):

    review = state["agent_results"]["critic_agent"]["review"]

    facts = review["verified_facts"]

    timeout = facts.get("timeout_evidence")

    lines = [
        f"# Investigation Report - {state['incident_id']}",
        "",
        f"Validation status: {review['status']}",
        "",
        "## Verified Findings",
        "",
        f"- Total orders: {facts.get('total_orders', 'Unknown')}",
        f"- Missing payments: {facts.get('missing_count', 'Unknown')}",
        f"- Missing rate (%): {facts.get('missing_rate_percent', 'Unknown')}",
        f"- Payment mismatches: {facts.get('mismatch_count', 'Unknown')}"
    ]

    if "missing_amount_cents" in facts:

        amount = facts["missing_amount_cents"] / 100

        lines.append(
            f"- Affected order amount: EUR {amount:,.2f}"
        )

    lines.extend([
        "",
        "## Root Cause Analysis",
        ""
    ])

    if timeout:

        lines.extend([
            "- Observed failure: payment batch ingestion timeout.",
            f"- Pipeline: {timeout['pipeline']}",
            f"- Run ID: {timeout['run_id']}",
            f"- Timestamp: {timeout['timestamp']}",
            f"- Evidence: {timeout['log_id']}",
            f"- Log message: {timeout['message']}"
        ])

    else:

        lines.append(
            "Insufficient evidence to establish the immediate cause."
        )

    lines.extend([
        "",
        "## Limitations",
        ""
    ])

    for limitation in review["limitations"]:

        lines.append(f"- {limitation}")

    for issue in review["issues"]:

        lines.append(f"- {issue}")

    response = await model.ainvoke([
        SystemMessage(
            content="""
            You are DataSentinel AI's Reporter Agent.

            Generate a short recommended recovery plan from
            the verified investigation facts.

            Do not invent causes, metrics or incident details.
            Recommendations must remain proposals.
            Require human approval before corrective actions.
            """
        ),
        HumanMessage(
            content=json.dumps(
                review,
                ensure_ascii=False
            )
        )
    ])

    lines.extend([
        "",
        "## AI-Generated Recovery Recommendations",
        "",
        str(response.content),
        "",
        "## Human Approval",
        "",
        "Human approval is required before remediation.",
        "No corrective action has been executed."
    ])

    report = "\n".join(lines)

    return {
        "report": report,
        "agent_results": {
            **state["agent_results"],
            "reporter_agent": {
                "answer": str(response.content)
            }
        },
        "approval_required": True,
        "trace": state["trace"] + [
            {
                "agent": "reporter_agent",
                "event": "completed"
            }
        ]
    }
    