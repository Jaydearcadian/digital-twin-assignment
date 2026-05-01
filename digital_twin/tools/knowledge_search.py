"""
Knowledge search tool for the digital twin.

Uses ChromaDB RAG to retrieve relevant context from the knowledge base.
Exposes both the function and its LiteLLM-compatible tool schema.
"""

from ..rag.store import get_collection
from ..rag.embeddings import retrieve_context


TOOL_SCHEMA = {
    "type": "function",
    "function": {
        "name": "search_knowledge",
        "description": (
            "Search the knowledge base for information about this person. "
            "Use this tool whenever you need to answer a question about the "
            "person's background, skills, projects, experience, or contact "
            "information. Always check the knowledge base before answering — "
            "never guess."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "The search query describing what information you need.",
                },
            },
            "required": ["query"],
        },
    },
}


def search_knowledge(query: str) -> str:
    collection = get_collection()
    context = retrieve_context(query, collection)

    if not context:
        return (
            "No relevant information found in the knowledge base for this query. "
            "Tell the user you don't have information about this topic yet."
        )

    return context
