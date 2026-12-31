import json

from rag.vector_store import search_documents

from knowledge_graph.graph_store import (
    build_knowledge_graph,
    get_graph_context
)


def graph_retrieval(
    query: str,
    top_k: int = 3,
    max_hops: int = 3
) -> dict:

    if not 1 <= max_hops <= 3:
        raise ValueError("Invalid max_hops")

    # 1. Semantic retrieval

    documents = search_documents(
        query,
        top_k=top_k
    )

    # 2. Load the knowledge graph

    graph = build_knowledge_graph()

    nodes = {}
    relationships = {}
    seed_ids = []

    # 3. Expand retrieved documents using graph relationships

    for document in documents:

        seed_id = document["id"]

        if seed_id not in graph:
            continue

        seed_ids.append(seed_id)

        context = get_graph_context(
            graph,
            seed_id=seed_id,
            max_hops=max_hops
        )

        for node in context["nodes"]:
            nodes[node["id"]] = node

        for relationship in context["relationships"]:

            key = (
                relationship["source"],
                relationship["target"],
                relationship["relation"]
            )

            relationships[key] = relationship

    # 4. Return enriched investigation context

    return {
        "incident_id": "INC001",
        "query": query,
        "retrieved_documents": documents,
        "graph_context": {
            "seed_ids": seed_ids,
            "nodes": list(nodes.values()),
            "relationships": list(relationships.values())
        }
    }


if __name__ == "__main__":

    result = graph_retrieval(
        query="Why are payments missing in INC001?",
        top_k=3,
        max_hops=3
    )

    print(json.dumps(result, indent=2))