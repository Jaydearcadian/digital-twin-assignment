"""
Vector store singleton for the digital twin.
Rebuilds the ChromaDB collection from knowledge files on first access.
"""

import chromadb

from .embeddings import build_vector_store

_collection: chromadb.Collection | None = None


def get_collection(force_rebuild: bool = False) -> chromadb.Collection:
    global _collection
    if _collection is None or force_rebuild:
        _collection = build_vector_store()
    return _collection


def rebuild_collection():
    global _collection
    _collection = build_vector_store()
    return _collection
