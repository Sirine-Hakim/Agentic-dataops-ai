from mcp.server import MCPServer
from tools import sql_tools


# Initialize MCP Server
mcp = MCPServer("DataSentinel SQL Server")


@mcp.tool()
def get_database_schema() -> dict:
    """Retrieve database tables, columns and relationships."""

    return sql_tools.get_database_schema()


@mcp.tool()
def execute_sql(query: str, max_rows: int = 100) -> dict:
    """Execute a secure read-only SQL query."""

    return sql_tools.execute_sql(query, max_rows)


if __name__ == "__main__":

    mcp.run(
        transport="streamable-http",
        host="127.0.0.1",
        port=8001
    )