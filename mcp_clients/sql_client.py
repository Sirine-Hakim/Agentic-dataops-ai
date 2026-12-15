import json
import anyio

from mcp import Client


MCP_URL = "http://127.0.0.1:8001/mcp"


def extract_data(response):
    """Extract JSON data from an MCP tool response."""

    if response.is_error:
        raise RuntimeError(f"MCP tool failed: {response.content}")

    # Structured response
    if response.structured_content is not None:
        return response.structured_content

    # Fallback: JSON text response
    for block in response.content:

        text = getattr(block, "text", None)

        if text is not None:
            try:
                data = json.loads(text)

                if isinstance(data, dict):
                    return data

            except json.JSONDecodeError:
                continue

    raise ValueError(
        f"No JSON data found in response: {response.content}"
    )


async def main():

    async with Client(MCP_URL) as client:

        print("Connected to DataSentinel MCP Server")

        # Discover tools
        tools = await client.list_tools()

        print("\nAvailable tools:")

        for tool in tools.tools:
            print(f"- {tool.name}: {tool.description}")

        # Retrieve database schema
        schema = await client.call_tool(
            "get_database_schema",
            {}
        )

        schema_data = extract_data(schema)

        print("\nDatabase tables:")
        print(list(schema_data.keys()))

        # Execute SQL query
        result = await client.call_tool(
            "execute_sql",
            {
                "query": "SELECT COUNT(*) AS total_orders FROM orders"
            }
        )

        result_data = extract_data(result)

        print("\nSQL query result:")
        print(json.dumps(result_data, indent=2))


if __name__ == "__main__":
    anyio.run(main)