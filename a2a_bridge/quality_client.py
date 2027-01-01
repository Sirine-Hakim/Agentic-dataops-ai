import json
import uuid
import anyio
import httpx

from workflows.investigation_state import (
    merge_evidence
)


BASE_URL = "http://127.0.0.1:9002"


async def request_quality_investigation(
    incident_id,
    question
):

    async with httpx.AsyncClient(
        timeout=600.0
    ) as client:

        response = await client.get(
            f"{BASE_URL}/.well-known/agent-card.json"
        )

        response.raise_for_status()

        card = response.json()

        print(f"Discovered A2A agent: {card['name']}")

        endpoint = next(
            interface["url"]
            for interface in card["supportedInterfaces"]
            if interface["protocolBinding"] == "JSONRPC"
            and interface["protocolVersion"] == "1.0"
        )

        if endpoint.rstrip("/") != BASE_URL:
            raise RuntimeError("Unexpected A2A endpoint")

        response = await client.post(
            endpoint,
            headers={
                "A2A-Version": "1.0"
            },
            json={
                "jsonrpc": "2.0",
                "id": str(uuid.uuid4()),
                "method": "SendMessage",
                "params": {
                    "message": {
                        "messageId": str(uuid.uuid4()),
                        "role": "ROLE_USER",
                        "parts": [
                            {
                                "text": json.dumps({
                                    "incident_id": incident_id,
                                    "question": question
                                })
                            }
                        ]
                    },
                    "configuration": {
                        "returnImmediately": False
                    }
                }
            }
        )

        response.raise_for_status()

        body = response.json()

        if "error" in body:
            raise RuntimeError(body["error"])

        task = body["result"]["task"]

        if task["status"]["state"] != "TASK_STATE_COMPLETED":
            raise RuntimeError(
                f"A2A task failed: {task['status']}"
            )

        for artifact in task.get("artifacts", []):

            for part in artifact.get("parts", []):

                if "text" in part:

                    payload = json.loads(part["text"])

                    if payload["incident_id"] != incident_id:
                        raise RuntimeError(
                            "Unexpected incident ID"
                        )

                    return {
                        "task_id": task["id"],
                        **payload
                    }

        raise RuntimeError("No A2A artifact received")


async def delegate_quality_agent(state):

    result = await request_quality_investigation(
        state["incident_id"],
        state["question"]
    )

    return {
        "status": "running",

        "evidence": merge_evidence(
            state["evidence"],
            result["evidence"]
        ),

        "agent_results": {
            **state["agent_results"],
            "data_quality_agent": result["agent_result"]
        },

        "trace": state["trace"] + [
            {
                "agent": "data_quality_agent",
                "event": "completed",
                "transport": "A2A",
                "task_id": result["task_id"]
            }
        ]
    }


async def main():

    result = await request_quality_investigation(
        "INC001",
        "Detect missing payments and payment mismatches."
    )

    print(json.dumps(result, indent=2))


if __name__ == "__main__":

    anyio.run(main)