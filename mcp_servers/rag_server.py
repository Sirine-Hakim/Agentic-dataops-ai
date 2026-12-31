from mcp.server import MCPServer
from rag.vector_store import search_documents

mcp = MCPServer("DataSentinel RAG Server")


@mcp.tool()
def search_incident_documents(
    query: str,
    top_k: int = 3
) -> dict:
    """
    Retrieve relevant incident logs and operational
    documentation using semantic search.
    """

    results = search_documents(query, top_k)

    return {
        "incident_id": "INC001",
        "query": query,
        "results": results
    }


if __name__ == "__main__":

    mcp.run(
        transport="streamable-http",
        host="127.0.0.1",
        port=8003
    )