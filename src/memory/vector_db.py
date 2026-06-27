import chromadb
from chromadb.config import Settings
import hashlib

class VectorStorage:
    def __init__(self, host="chromadb", port=8000):
        # Connect to ChromaDB running in docker (host=chromadb)
        # Using HttpClient as we are connecting to a server
        try:
            self.client = chromadb.HttpClient(host=host, port=port)
            self.collection = self.client.get_or_create_collection(name="aro_research_memory")
        except Exception as e:
            print(f"Warning: Could not connect to ChromaDB at {host}:{port}. Error: {e}")
            self.client = None
            self.collection = None

    def _generate_id(self, text: str) -> str:
        return hashlib.md5(text.encode('utf-8')).hexdigest()

    def store(self, content: str, source: str):
        if not self.collection:
            return
            
        try:
            # Chunking could be done here if the content is too large. 
            # For simplicity, we store it directly.
            doc_id = self._generate_id(content)
            self.collection.add(
                documents=[content],
                metadatas=[{"source": source}],
                ids=[doc_id]
            )
        except Exception as e:
            print(f"Error storing in ChromaDB: {e}")

    def retrieve(self, query: str, n_results: int = 3) -> list:
        if not self.collection:
            return []
            
        try:
            results = self.collection.query(
                query_texts=[query],
                n_results=n_results
            )
            
            # results["documents"] is a list of lists.
            if results and "documents" in results and results["documents"]:
                return results["documents"][0]
            return []
        except Exception as e:
            print(f"Error retrieving from ChromaDB: {e}")
            return []
