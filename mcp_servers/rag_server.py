from rag.graph_retriever import graph_retrieval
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


@mcp.tool()
def search_graph_context(
    query: str,
    top_k: int = 3,
    max_hops: int = 3
) -> dict:
    """
    Retrieve incident evidence using semantic search
    enriched with knowledge graph relationships.
    """

    return graph_retrieval(
        query=query,
        top_k=top_k,
        max_hops=max_hops
    )

if __name__ == "__main__":

    mcp.run(
        transport="streamable-http",
        host="127.0.0.1",
        port=8003
    )