from pathlib import Path
import json

import chromadb
import ollama


BASE_DIR = Path(__file__).resolve().parents[1]
CHROMA_PATH = BASE_DIR / "data" / "chroma"

EMBEDDING_MODEL = "nomic-embed-text"
COLLECTION_NAME = "datasentinel_inc001_nomic_v1"

ollama_client = ollama.Client(
    host="http://127.0.0.1:11434"
)


def get_collection():

    client = chromadb.PersistentClient(
        path=str(CHROMA_PATH)
    )

    return client.get_or_create_collection(
        name=COLLECTION_NAME,
        embedding_function=None
    )


def generate_embeddings(texts, prefix):

    response = ollama_client.embed(
        model=EMBEDDING_MODEL,
        input=[f"{prefix}: {text}" for text in texts]
    )

    return response["embeddings"]


def index_documents():

    collection = get_collection()

    documents = []
    ids = []
    metadatas = []

    # Index technical documentation

    for path in sorted(
        (BASE_DIR / "knowledge_base").rglob("*.md")
    ):

        content = path.read_text(
            encoding="utf-8-sig"
        ).strip()

        if not content:
            continue

        source = path.relative_to(BASE_DIR).as_posix()

        documents.append(content)
        ids.append(source)

        metadatas.append({
            "source": source,
            "type": "runbook"
        })

    # Index ETL logs

    log_path = BASE_DIR / "data" / "logs" / "INC001.jsonl"

    with log_path.open(encoding="utf-8-sig") as file:

        for line_number, line in enumerate(file, start=1):

            if not line.strip():
                continue

            log = json.loads(line)

            documents.append(json.dumps(log))
            ids.append(f"INC001-log-{line_number}")

            metadatas.append({
                "source": "data/logs/INC001.jsonl",
                "type": "etl_log",
                "line": line_number,
                "incident_id": "INC001"
            })

    embeddings = generate_embeddings(
        documents,
        prefix="search_document"
    )

    collection.upsert(
        ids=ids,
        documents=documents,
        embeddings=embeddings,
        metadatas=metadatas
    )

    print(f"Indexed documents: {collection.count()}")


def search_documents(query, top_k=3):

    if not query.strip():
        raise ValueError("Query cannot be empty")

    if not 1 <= top_k <= 10:
        raise ValueError("Invalid top_k")

    collection = get_collection()

    if collection.count() == 0:
        raise RuntimeError("Index documents first")

    query_embedding = generate_embeddings(
        [query],
        prefix="search_query"
    )

    results = collection.query(
        query_embeddings=query_embedding,
        n_results=min(top_k, collection.count()),
        include=[
            "documents",
            "metadatas",
            "distances"
        ]
    )

    return [
        {
            "id": doc_id,
            "content": document,
            "metadata": metadata,
            "distance": distance
        }
        for doc_id, document, metadata, distance in zip(
            results["ids"][0],
            results["documents"][0],
            results["metadatas"][0],
            results["distances"][0]
        )
    ]


if __name__ == "__main__":

    index_documents()

    results = search_documents(
        "Why are payments missing from the database?"
    )

    print(json.dumps(results, indent=2))