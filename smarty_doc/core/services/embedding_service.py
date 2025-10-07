"""Shared embedding service for text embeddings."""

import logging
from typing import List, Dict, Any, Optional

from .base_service import BaseService

logger = logging.getLogger(__name__)


class EmbeddingService(BaseService):
    """Shared embedding service for text embeddings."""
    
    def __init__(self, config_path: Optional[str] = None):
        super().__init__(config_path)
        self._setup_embedding_component()
    
    def _setup_embedding_component(self):
        """Setup embedding component based on configuration."""
        embedding_config = self.config.get("embedding", {})
        
        if "provider" in embedding_config:
            # API provider
            self.provider_type = "api"
            self.provider = embedding_config["provider"]
        else:
            # Local provider
            self.provider_type = "local"
            self.model_path = embedding_config.get("model_path", "")
        
        logger.info(f"Embedding Service initialized: {self.provider_type}")
    
    def embed(self, text: str) -> List[float]:
        """Generate embedding for single text."""
        try:
            logger.debug(f"Generating embedding for text: {text[:100]}...")
            
            # This would integrate with actual embedding component
            # For now, return mock embedding
            embedding = [0.1] * 384  # Mock 384-dimensional embedding
            
            logger.debug("Embedding generated successfully")
            return embedding
            
        except Exception as e:
            logger.error(f"Error generating embedding: {e}")
            raise
    
    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for multiple texts."""
        try:
            logger.debug(f"Generating embeddings for {len(texts)} texts")
            
            embeddings = []
            for text in texts:
                embedding = self.embed(text)
                embeddings.append(embedding)
            
            logger.debug(f"Generated {len(embeddings)} embeddings")
            return embeddings
            
        except Exception as e:
            logger.error(f"Error generating batch embeddings: {e}")
            raise
    
    def embed_query(self, query: str) -> List[float]:
        """Generate embedding for search query."""
        try:
            logger.debug(f"Generating query embedding: {query[:100]}...")
            
            # Query embeddings might be different from document embeddings
            # For now, use the same method
            return self.embed(query)
            
        except Exception as e:
            logger.error(f"Error generating query embedding: {e}")
            raise
    
    def get_embedding_info(self) -> Dict[str, Any]:
        """Get embedding model information."""
        embedding_config = self.config.get("embedding", {})
        
        return {
            "provider_type": self.provider_type,
            "provider": embedding_config.get("provider", "local"),
            "model": embedding_config.get("model", embedding_config.get("model_path", "unknown")),
            "dimension": 384,  # Would be actual dimension
            "device": embedding_config.get("device", "auto")
        }

