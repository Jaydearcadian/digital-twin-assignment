"""
Embedding and ChromaDB vector store using LiteLLM for embedding generation.
Provider-agnostic: works with OpenAI, Cohere, Vertex AI, or any LiteLLM-supported provider.
"""

import os
from pathlib import Path

import chromadb
from litellm import embedding


KNOWLEDGE_DIR = Path(__file__).parent.parent.parent / "knowledge"


def get_embedding_model() -> str:
    return os.getenv("EMBEDDING_MODEL", "text-embedding-3-small")


def get_embedding(text: str) -> list[float]:
    model = get_embedding_model()
    try:
        response = embedding(model=model, input=[text])
        return response.data[0]["embedding"]
    except Exception as e:
        raise RuntimeError(
            f"Embedding generation failed for model '{model}'.\n"
            f"Make sure your API key is set in the .env file.\n"
            f"- For {model}: set OPENAI_API_KEY or COHERE_API_KEY or the appropriate env var.\n"
            f"- Also set DEEPSEEK_API_KEY for the LLM if using DeepSeek.\n"
            f"Details: cp .env.example .env  then edit .env with your keys.\n"
            f"Original error: {e}"
        ) from e


def load_documents() -> list[str]:
    docs = []
    if not KNOWLEDGE_DIR.exists():
        return docs
    for file in sorted(KNOWLEDGE_DIR.iterdir()):
        if file.suffix == ".txt":
            with open(file, encoding="utf-8") as f:
                docs.append(f.read())
    return docs


def chunk_text(text: str, size: int = 500) -> list[str]:
    return [text[i : i + size] for i in range(0, len(text), size)]


def build_vector_store(collection_name: str = "digital_twin_knowledge"):
    chroma_client = chromadb.Client()
    collection = chroma_client.get_or_create_collection(name=collection_name)

    docs = load_documents()
    if not docs:
        return collection

    for doc_index, doc in enumerate(docs):
        chunks = chunk_text(doc)
        for i, chunk in enumerate(chunks):
            collection.add(
                documents=[chunk],
                embeddings=[get_embedding(chunk)],
                ids=[f"doc_{doc_index}_chunk_{i}_{hash(chunk)}"],
            )

    return collection


def retrieve_context(question: str, collection, n_results: int = 3) -> str:
    query_embedding = get_embedding(question)
    results = collection.query(query_embeddings=[query_embedding], n_results=n_results)
    documents = results.get("documents", [[]])
    return "\n\n---\n\n".join(documents[0]) if documents[0] else ""
