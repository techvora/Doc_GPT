"""RAG Service using shared core components."""

import logging
from typing import List, Dict, Any, Optional, Generator
import sys
from pathlib import Path

# Add core to path
sys.path.append(str(Path(__file__).parent.parent.parent / "core"))

from core.services import IngestService, LLMService, EmbeddingService, VectorStoreService

logger = logging.getLogger(__name__)


class RAGService:
    """RAG Service that combines ingest, LLM, and vector store services."""
    
    def __init__(self, config_path: Optional[str] = None):
        """Initialize RAG service with shared components."""
        self.config_path = config_path
        
        # Initialize shared services
        self.ingest_service = IngestService(config_path)
        self.llm_service = LLMService(config_path)
        self.embedding_service = EmbeddingService(config_path)
        self.vector_store_service = VectorStoreService(config_path)
        
        logger.info("RAG Service initialized with shared core components")
    
    def ingest_documents(self, documents: List[str], metadata: Optional[List[Dict[str, Any]]] = None) -> List[str]:
        """Ingest documents into the vector store."""
        logger.info(f"Ingesting {len(documents)} documents")
        
        # Use shared ingest service
        result = self.ingest_service.ingest_files(documents, metadata)
        
        if result["status"] == "completed":
            # Extract document IDs from results
            doc_ids = []
            for res in result["results"]:
                if res["status"] == "success":
                    doc_ids.extend(res.get("document_ids", []))
            
            logger.info(f"Successfully ingested {len(doc_ids)} documents")
            return doc_ids
        else:
            logger.error("Failed to ingest documents")
            return []
    
    def ingest_text(self, text: str, metadata: Optional[Dict[str, Any]] = None) -> List[str]:
        """Ingest text content directly."""
        logger.info("Ingesting text content")
        
        result = self.ingest_service.ingest_text(text, metadata)
        
        if result["status"] == "success":
            logger.info(f"Successfully ingested text: {len(result['document_ids'])} chunks")
            return result["document_ids"]
        else:
            logger.error("Failed to ingest text")
            return []
    
    def query_documents(self, question: str, top_k: int = 5) -> Dict[str, Any]:
        """Query documents using RAG (Retrieval Augmented Generation)."""
        logger.info(f"Querying documents: {question}")
        
        try:
            # Search for relevant documents
            relevant_docs = self.vector_store_service.search_by_text(question, top_k)
            
            if not relevant_docs:
                return {
                    "answer": "No relevant documents found.",
                    "sources": [],
                    "context": ""
                }
            
            # Prepare context from relevant documents
            context = "\n\n".join([doc["text"] for doc in relevant_docs])
            
            # Create prompt with context
            prompt = f"""Based on the following context, answer the question. If the answer is not in the context, say so.

Context:
{context}

Question: {question}

Answer:"""
            
            # Generate answer using LLM
            answer = self.llm_service.complete(prompt)
            
            return {
                "answer": answer,
                "sources": relevant_docs,
                "context": context
            }
            
        except Exception as e:
            logger.error(f"Error querying documents: {e}")
            return {
                "answer": f"Error processing query: {str(e)}",
                "sources": [],
                "context": ""
            }
    
    def stream_query_documents(self, question: str, top_k: int = 5) -> Generator[str, None, None]:
        """Stream query documents using RAG."""
        logger.info(f"Streaming query: {question}")
        
        try:
            # Search for relevant documents
            relevant_docs = self.vector_store_service.search_by_text(question, top_k)
            
            if not relevant_docs:
                yield "No relevant documents found."
                return
            
            # Prepare context from relevant documents
            context = "\n\n".join([doc["text"] for doc in relevant_docs])
            
            # Create prompt with context
            prompt = f"""Based on the following context, answer the question. If the answer is not in the context, say so.

Context:
{context}

Question: {question}

Answer:"""
            
            # Stream answer using LLM
            for chunk in self.llm_service.stream(prompt):
                yield chunk
                
        except Exception as e:
            logger.error(f"Error streaming query: {e}")
            yield f"Error processing query: {str(e)}"
    
    def chat_with_documents(self, messages: List[Dict[str, str]], top_k: int = 5) -> str:
        """Chat with documents using conversation history."""
        logger.info(f"Chat with documents: {len(messages)} messages")
        
        try:
            # Get the last user message
            user_message = None
            for message in reversed(messages):
                if message["role"] == "user":
                    user_message = message["content"]
                    break
            
            if not user_message:
                return "No user message found."
            
            # Query documents
            result = self.query_documents(user_message, top_k)
            
            # Create chat prompt
            chat_prompt = f"""Based on the following context and conversation history, provide a helpful response.

Context:
{result['context']}

Conversation History:
{self._format_messages(messages[:-1])}

Current Question: {user_message}

Response:"""
            
            return self.llm_service.complete(chat_prompt)
            
        except Exception as e:
            logger.error(f"Error in chat with documents: {e}")
            return f"Error processing chat: {str(e)}"
    
    def _format_messages(self, messages: List[Dict[str, str]]) -> str:
        """Format messages for chat context."""
        formatted = []
        for message in messages:
            role = message["role"]
            content = message["content"]
            if role == "user":
                formatted.append(f"Human: {content}")
            elif role == "assistant":
                formatted.append(f"Assistant: {content}")
        return "\n".join(formatted)
    
    def delete_documents(self, document_ids: List[str]):
        """Delete documents from vector store."""
        logger.info(f"Deleting {len(document_ids)} documents")
        
        result = self.vector_store_service.delete_documents(document_ids)
        
        if result["status"] == "success":
            logger.info(f"Successfully deleted {result['deleted_count']} documents")
        else:
            logger.error(f"Failed to delete documents: {result.get('error', 'Unknown error')}")
    
    def get_stats(self) -> Dict[str, Any]:
        """Get RAG service statistics."""
        return {
            "llm_info": self.llm_service.get_model_info(),
            "embedding_info": self.embedding_service.get_embedding_info(),
            "vector_store_info": self.vector_store_service.get_stats(),
            "ingest_stats": self.ingest_service.get_document_stats()
        }


# Example usage
if __name__ == "__main__":
    # Initialize RAG service
    rag = RAGService()
    
    # Example documents
    documents = [
        "Artificial Intelligence (AI) is intelligence demonstrated by machines.",
        "Machine Learning is a subset of AI that focuses on algorithms.",
        "Deep Learning uses neural networks with multiple layers."
    ]
    
    # Ingest documents
    doc_ids = rag.ingest_documents(documents)
    print(f"Ingested {len(doc_ids)} documents")
    
    # Query documents
    result = rag.query_documents("What is AI?")
    print(f"Answer: {result['answer']}")
    print(f"Sources: {len(result['sources'])} documents")