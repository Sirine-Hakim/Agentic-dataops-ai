from pathlib import Path
import json

import networkx as nx


BASE_DIR = Path(__file__).resolve().parents[1]


def build_knowledge_graph():

    graph = nx.DiGraph()

    # 1. Database entities

    for table in [
        "customers",
        "orders",
        "order_items",
        "products",
        "payments"
    ]:
        graph.add_node(
            f"table:{table}",
            type="database_table",
            name=table
        )

    graph.add_edge(
        "table:payments",
        "table:orders",
        relation="REFERENCES"
    )

    graph.add_edge(
        "table:orders",
        "table:customers",
        relation="REFERENCES"
    )

    graph.add_edge(
        "table:order_items",
        "table:orders",
        relation="REFERENCES"
    )

    graph.add_edge(
        "table:order_items",
        "table:products",
        relation="REFERENCES"
    )

    # 2. Pipeline lineage

    pipeline_id = "pipeline:payments_ingestion"

    graph.add_node(
        pipeline_id,
        type="etl_pipeline"
    )

    graph.add_edge(
        pipeline_id,
        "table:payments",
        relation="WRITES_TO"
    )

    # 3. Incident

    graph.add_node(
        "INC001",
        type="incident"
    )

    # 4. Operational documentation

    runbook_id = "knowledge_base/runbooks/payments_ingestion.md"

    graph.add_node(
        runbook_id,
        type="runbook"
    )

    graph.add_edge(
        runbook_id,
        pipeline_id,
        relation="DESCRIBES"
    )

    # 5. Extract entities and relationships from ETL logs

    log_path = BASE_DIR / "data" / "logs" / "INC001.jsonl"

    with log_path.open(encoding="utf-8-sig") as file:

        for line_number, line in enumerate(file, start=1):

            if not line.strip():
                continue

            log = json.loads(line)

            log_id = f"INC001-log-{line_number}"

            run_id = f"run:{log['run_id']}"

            log_pipeline_id = f"pipeline:{log['pipeline']}"

            graph.add_node(
                log_id,
                type="etl_log",
                timestamp=log["timestamp"],
                level=log["level"],
                message=log["message"],
                source="data/logs/INC001.jsonl",
                line=line_number
            )

            graph.add_node(
                run_id,
                type="pipeline_run"
            )

            graph.add_node(
                log_pipeline_id,
                type="etl_pipeline"
            )

            graph.add_edge(
                "INC001",
                log_id,
                relation="HAS_EVIDENCE"
            )

            graph.add_edge(
                log_id,
                run_id,
                relation="BELONGS_TO"
            )

            graph.add_edge(
                run_id,
                log_pipeline_id,
                relation="EXECUTES"
            )

    return graph


def get_graph_context(graph, seed_id, max_hops=2):

    if seed_id not in graph:
        raise ValueError("Unknown graph entity")

    if not 1 <= max_hops <= 3:
        raise ValueError("max_hops must be between 1 and 3")

    neighbors = nx.single_source_shortest_path_length(
        graph.to_undirected(),
        seed_id,
        cutoff=max_hops
    )

    subgraph = graph.subgraph(neighbors.keys())

    nodes = [
        {"id": node_id, **attributes}
        for node_id, attributes in subgraph.nodes(data=True)
    ]

    relationships = [
        {
            "source": source,
            "target": target,
            **attributes
        }
        for source, target, attributes
        in subgraph.edges(data=True)
    ]

    return {
        "seed": seed_id,
        "nodes": nodes,
        "relationships": relationships
    }


if __name__ == "__main__":

    graph = build_knowledge_graph()

    print("Knowledge Graph created successfully")
    print(f"Nodes: {graph.number_of_nodes()}")
    print(f"Relationships: {graph.number_of_edges()}")

    context = get_graph_context(
        graph,
        seed_id="INC001-log-2",
        max_hops=3
    )

    print(json.dumps(context, indent=2))