from langchain_core.messages import SystemMessage
from langgraph.graph import StateGraph, MessagesState, START, END
from langgraph.prebuilt import ToolNode, tools_condition


SYSTEM_PROMPT = """
You are DataSentinel AI, a data investigation agent.

Your responsibilities:
- Understand business questions.
- Inspect the database schema.
- Generate and execute read-only SQL queries.
- Analyze results and provide evidence-based answers.

Rules:
- Never invent data.
- Use database tools for business questions.
- Never modify the database.
- Monetary values are stored in cents.
- Convert cents to euros when appropriate.
- Answer in the user's language.
"""


def build_sql_graph(model, tools, system_prompt=SYSTEM_PROMPT):

    model_with_tools = model.bind_tools(tools)

    async def llm_node(state: MessagesState):

        response = await model_with_tools.ainvoke(
            [
                SystemMessage(content=system_prompt),
                *state["messages"]
            ]
        )

        return {"messages": [response]}

    graph = StateGraph(MessagesState)

    graph.add_node("llm", llm_node)

    graph.add_node(
        "tools",
        ToolNode(tools, handle_tool_errors=True)
    )

    graph.add_edge(START, "llm")

    graph.add_conditional_edges(
        "llm",
        tools_condition,
        {
            "tools": "tools",
            END: END
        }
    )

    graph.add_edge("tools", "llm")

    return graph.compile()