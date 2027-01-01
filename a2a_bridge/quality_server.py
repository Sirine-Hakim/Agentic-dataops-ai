import json
import uvicorn

from starlette.applications import Starlette

from a2a.helpers import (
    get_message_text,
    new_task_from_user_message,
    new_text_message,
    new_text_part
)

from a2a.server.agent_execution import AgentExecutor
from a2a.server.request_handlers import DefaultRequestHandler

from a2a.server.routes import (
    create_agent_card_routes,
    create_jsonrpc_routes
)

from a2a.server.tasks import (
    InMemoryTaskStore,
    TaskUpdater
)

from a2a.types import (
    AgentCard,
    AgentCapabilities,
    AgentInterface,
    AgentSkill,
    TaskState
)

from langchain_ollama import ChatOllama

from workflows.investigation_graph import execute_worker

from workflows.investigation_state import (
    create_investigation_state
)


class DataQualityExecutor(AgentExecutor):

    async def execute(self, context, event_queue):

        task = context.current_task

        if task is None:

            task = new_task_from_user_message(
                context.message
            )

            await event_queue.enqueue_event(task)

        updater = TaskUpdater(
            event_queue=event_queue,
            task_id=task.id,
            context_id=task.context_id
        )

        await updater.update_status(
            state=TaskState.TASK_STATE_WORKING,
            message=new_text_message(
                "Data quality investigation in progress."
            )
        )

        try:

            request = json.loads(
                get_message_text(context.message)
            )

            incident_id = request["incident_id"]

            if incident_id != "INC001":
                raise ValueError("Unsupported incident")

            state = create_investigation_state(
                incident_id,
                request["question"]
            )

            model = ChatOllama(
                model="qwen2.5:7b-instruct",
                temperature=0
            )

            result = await execute_worker(
                model,
                state,
                "data_quality_agent"
            )

            payload = {
                "incident_id": incident_id,
                "agent_result": result["agent_results"][
                    "data_quality_agent"
                ],
                "evidence": result["evidence"]
            }

            await updater.add_artifact(
                parts=[
                    new_text_part(
                        text=json.dumps(payload),
                        media_type="text/plain"
                    )
                ]
            )

            await updater.update_status(
                state=TaskState.TASK_STATE_COMPLETED,
                message=new_text_message(
                    "Investigation completed."
                )
            )

        except Exception as exc:

            print(f"A2A execution failed: {exc}")

            await updater.update_status(
                state=TaskState.TASK_STATE_FAILED,
                message=new_text_message(
                    "Data quality investigation failed."
                )
            )

    async def cancel(self, context, event_queue):

        raise NotImplementedError(
            "Cancellation is not supported."
        )


skill = AgentSkill(
    id="data_quality_investigation",
    name="Data Quality Investigation",
    description="Detect missing payments and amount mismatches.",
    tags=["dataops", "data-quality", "incident-analysis"],
    examples=["Investigate missing payments in INC001"],
    input_modes=["text/plain"],
    output_modes=["text/plain"]
)


agent_card = AgentCard(
    name="DataSentinel Data Quality Agent",
    description="Remote Data Quality Agent using MCP and LangGraph.",
    version="1.0.0",
    default_input_modes=["text/plain"],
    default_output_modes=["text/plain"],
    capabilities=AgentCapabilities(
        streaming=False
    ),
    supported_interfaces=[
        AgentInterface(
            protocol_binding="JSONRPC",
            protocol_version="1.0",
            url="http://127.0.0.1:9002/"
        )
    ],
    skills=[skill]
)


request_handler = DefaultRequestHandler(
    agent_executor=DataQualityExecutor(),
    task_store=InMemoryTaskStore(),
    agent_card=agent_card
)


app = Starlette(
    routes=[
        *create_agent_card_routes(agent_card),
        *create_jsonrpc_routes(request_handler, "/")
    ]
)


if __name__ == "__main__":

    uvicorn.run(
        app,
        host="127.0.0.1",
        port=9002
    )