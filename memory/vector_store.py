# ZYRON/memory/vector_store.py
import chromadb
from chromadb.utils import embedding_functions
from typing import List, Dict, Any, Optional

class VectorStore:
    """
    Integrates ChromaDB locally to provide high-performance vector semantic memory.
    Maintains distinct collections for conversations, user preferences, projects, and notes.
    Generates embeddings locally using sentence-transformers (all-MiniLM-L6-v2) on CPU.
    """
    def __init__(self, persist_dir: str = "database/chroma"):
        self.persist_dir = persist_dir
        self.client = None
        self.collections: Dict[str, Any] = {}

    def _lazy_init(self):
        if self.client is None:
            self.client = chromadb.PersistentClient(path=self.persist_dir)
            # Load local CPU-based embedding function
            emb_fn = embedding_functions.SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")
            
            # Setup collections per context memory type
            self.collections["conversations"] = self.client.get_or_create_collection(
                name="zyron_conversations", embedding_function=emb_fn
            )
            self.collections["preferences"] = self.client.get_or_create_collection(
                name="zyron_preferences", embedding_function=emb_fn
            )
            self.collections["projects"] = self.client.get_or_create_collection(
                name="zyron_projects", embedding_function=emb_fn
            )
            self.collections["notes"] = self.client.get_or_create_collection(
                name="zyron_notes", embedding_function=emb_fn
            )

    def add_memory(self, collection_name: str, text: str, metadata: Dict[str, Any], doc_id: str):
        """
        Embeds and stores memory text inside target collection.
        """
        self._lazy_init()
        if collection_name not in self.collections:
            raise ValueError(f"Collection '{collection_name}' not found in vector store.")
            
        coll = self.collections[collection_name]
        coll.add(
            documents=[text],
            metadatas=[metadata],
            ids=[doc_id]
        )

    def search_memories(self, collection_name: str, query: str, limit: int = 3) -> List[Dict[str, Any]]:
        """
        Searches target collection and returns matching documents with metadata and distance scores.
        """
        self._lazy_init()
        if collection_name not in self.collections:
            return []
            
        coll = self.collections[collection_name]
        results = coll.query(
            query_texts=[query],
            n_results=limit
        )
        
        parsed = []
        if results and "documents" in results and results["documents"]:
            docs = results["documents"][0]
            metas = results["metadatas"][0] if "metadatas" in results else [{}]*len(docs)
            ids = results["ids"][0]
            distances = results["distances"][0] if "distances" in results else [0.0]*len(docs)
            
            for i in range(len(docs)):
                parsed.append({
                    "id": ids[i],
                    "text": docs[i],
                    "metadata": metas[i],
                    "distance": distances[i]
                })
        return parsed

    def delete_memory_entry(self, collection_name: str, doc_id: str):
        self._lazy_init()
        if collection_name in self.collections:
            self.collections[collection_name].delete(ids=[doc_id])
