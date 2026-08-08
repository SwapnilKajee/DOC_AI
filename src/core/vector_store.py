"""
Vector database operations using ChromaDB
"""

import chromadb
from chromadb.config import Settings
from typing import List, Dict, Any, Optional
import os
import hashlib
from src.utils.helpers import chunk_text

class VectorStore:
    """Handle vector database operations for document retrieval"""
    
    def __init__(self, persist_dir: str = "./data/vector_store", collection_name: str = "documents"):
        self.persist_dir = persist_dir
        self.collection_name = collection_name
        
        # Initialize ChromaDB client
        self.client = chromadb.PersistentClient(
            path=persist_dir,
            settings=Settings(anonymized_telemetry=False)
        )
        
        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"}
        )
    
    def add_documents(self, chunks: List[str], metadatas: Optional[List[Dict]] = None) -> int:
        """
        Add document chunks to the vector store
        
        Args:
            chunks: List of text chunks
            metadatas: Optional metadata for each chunk
            
        Returns:
            Number of chunks added
        """
        if not chunks:
            return 0
        
        # Generate IDs for each chunk
        ids = [f"chunk_{i}_{hashlib.md5(chunk.encode()).hexdigest()[:8]}" for i, chunk in enumerate(chunks)]
        
        # Prepare metadata
        if metadatas is None:
            metadatas = [{"source": "document", "chunk_index": i} for i in range(len(chunks))]
        
        # Add to collection
        self.collection.add(
            documents=chunks,
            ids=ids,
            metadatas=metadatas
        )
        
        return len(chunks)
    
    def search(self, query: str, n_results: int = 5) -> List[Dict[str, Any]]:
        """
        Search for relevant document chunks
        
        Args:
            query: Search query
            n_results: Number of results to return
            
        Returns:
            List of matching chunks with metadata
        """
        try:
            results = self.collection.query(
                query_texts=[query],
                n_results=n_results
            )
            
            # Format results
            formatted_results = []
            if results['documents'] and results['documents'][0]:
                for i, doc in enumerate(results['documents'][0]):
                    formatted_results.append({
                        'text': doc,
                        'metadata': results['metadatas'][0][i] if results['metadatas'] else {},
                        'distance': results['distances'][0][i] if results['distances'] else None
                    })
            
            return formatted_results
        except Exception as e:
            print(f"Error searching vector store: {e}")
            return []
    
    def clear(self) -> None:
        """Clear all documents from the collection"""
        try:
            self.client.delete_collection(self.collection_name)
            self.collection = self.client.get_or_create_collection(
                name=self.collection_name,
                metadata={"hnsw:space": "cosine"}
            )
        except Exception as e:
            print(f"Error clearing vector store: {e}")
    
    def count(self) -> int:
        """Get number of documents in the store"""
        try:
            return self.collection.count()
        except Exception:
            return 0