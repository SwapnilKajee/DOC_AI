"""
Ollama client for interacting with local AI models
"""

import ollama
from typing import List, Dict, Any, Optional

class OllamaClient:
    """Client for interacting with Ollama API"""
    
    def __init__(self, model_name: str = "llama3.1", embedding_model: str = "nomic-embed-text"):
        self.model_name = model_name
        self.embedding_model = embedding_model
        self.client = ollama.Client(host='http://localhost:11434')
        self.context_chunks = []  # Store retrieved context
    
    def generate_response_with_context(self, prompt: str, context_chunks: List[str]) -> str:
        """
        Generate a response using retrieved context chunks
        
        Args:
            prompt: User question
            context_chunks: Retrieved document chunks
            
        Returns:
            Generated response string
        """
        if not context_chunks:
            return "I don't have any document context to answer this question. Please upload and process documents first."
        
        # Build the prompt with context
        context_text = "\n\n---\n\n".join(context_chunks)
        
        full_prompt = f"""You are Doc_AI, a helpful assistant that answers questions based on provided documents.

IMPORTANT: Only use the information from the provided context to answer. If the answer cannot be found in the context, say "I don't have enough information to answer this based on the documents."

CONTEXT:
{context_text}

QUESTION: {prompt}

ANSWER:"""
        
        try:
            response = self.client.chat(
                model=self.model_name,
                messages=[
                    {'role': 'system', 'content': 'You are a helpful AI assistant that answers questions based on provided documents.'},
                    {'role': 'user', 'content': full_prompt}
                ]
            )
            return response['message']['content']
        except Exception as e:
            return f"Error generating response: {str(e)}"
    
    def generate_response(self, prompt: str) -> str:
        """
        Generate a response without context (for general chat)
        
        Args:
            prompt: User question
            
        Returns:
            Generated response string
        """
        try:
            response = self.client.chat(
                model=self.model_name,
                messages=[
                    {'role': 'system', 'content': 'You are a helpful AI assistant.'},
                    {'role': 'user', 'content': prompt}
                ]
            )
            return response['message']['content']
        except Exception as e:
            return f"Error generating response: {str(e)}"
    
    def generate_embedding(self, text: str) -> List[float]:
        """
        Generate embedding for a text string
        
        Args:
            text: Text to embed
            
        Returns:
            List of embedding vectors
        """
        try:
            response = self.client.embeddings(
                model=self.embedding_model,
                prompt=text
            )
            return response['embedding']
        except Exception as e:
            print(f"Error generating embedding: {e}")
            return []
    
    def test_connection(self) -> bool:
        """Test if Ollama is running and accessible"""
        try:
            response = self.client.list()
            return True
        except Exception:
            return False