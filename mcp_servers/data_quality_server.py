from mcp.server import MCPServer
from tools import data_quality_tools

mcp = MCPServer("DataSentinel Data Quality Server")


@mcp.tool()
def detect_missing_payments(
    dataset_id: str,
    max_examples: int = 10
) -> dict:
    """Detect orders without corresponding payments."""

    return data_quality_tools.detect_missing_payments(
        dataset_id, max_examples
    )


@mcp.tool()
def detect_payment_mismatches(dataset_id: str) -> dict:
    """Detect inconsistencies between order and payment amounts."""

    return data_quality_tools.detect_payment_mismatches(
        dataset_id
    )


if __name__ == "__main__":
    mcp.run(
        transport="streamable-http",
        host="127.0.0.1",
        port=8002
    )