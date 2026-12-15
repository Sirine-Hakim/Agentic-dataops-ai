import pytest

from mcp import Client
from mcp_servers.sql_server import mcp
from mcp_clients.sql_client import extract_data


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.mark.anyio
async def test_mcp_tool_discovery():

    async with Client(mcp) as client:

        result = await client.list_tools()

        tool_names = {
            tool.name for tool in result.tools
        }

        assert tool_names == {
            "get_database_schema",
            "execute_sql"
        }


@pytest.mark.anyio
async def test_mcp_database_schema():

    async with Client(mcp) as client:

        result = await client.call_tool(
            "get_database_schema",
            {}
        )

        schema = extract_data(result)

        assert set(schema.keys()) == {
            "customers",
            "products",
            "orders",
            "order_items",
            "payments"
        }


@pytest.mark.anyio
async def test_mcp_sql_execution():

    async with Client(mcp) as client:

        result = await client.call_tool(
            "execute_sql",
            {
                "query": "SELECT COUNT(*) AS total FROM orders"
            }
        )

        data = extract_data(result)

        assert data["rows"] == [[10000]]


@pytest.mark.anyio
async def test_mcp_reject_write_operations():

    async with Client(
        mcp,
        raise_exceptions=False
    ) as client:

        result = await client.call_tool(
            "execute_sql",
            {
                "query": "DELETE FROM orders"
            }
        )

        assert result.is_error is True