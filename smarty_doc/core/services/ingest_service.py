"""Shared ingest service for document processing."""

import logging
import tempfile
from pathlib import Path
from typing import List, Dict, Any, Optional, BinaryIO

from .base_service import BaseService

logger = logging.getLogger(__name__)


class IngestService(BaseService):
    """Shared ingest service for document processing."""
    
    def __init__(self, config_path: Optional[str] = None):
        super().__init__(config_path)
        self._setup_ingest_components()
    
    def _setup_ingest_components(self):
        """Setup ingest-specific components."""
        # This will be implemented based on the existing ingest logic
        # For now, we'll create a simplified version
        pass
    
    def ingest_file(self, file_path: str, metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Ingest a single file."""
        try:
            logger.info(f"Ingesting file: {file_path}")
            
            # Extract file content
            content = self._extract_file_content(file_path)
            
            # Process content
            processed_docs = self._process_content(content, metadata)
            
            # Store in vector store
            doc_ids = self._store_documents(processed_docs)
            
            return {
                "status": "success",
                "file_path": file_path,
                "document_ids": doc_ids,
                "processed_count": len(processed_docs)
            }
            
        except Exception as e:
            logger.error(f"Error ingesting file {file_path}: {e}")
            return {
                "status": "error",
                "file_path": file_path,
                "error": str(e)
            }
    
    def ingest_files(self, file_paths: List[str], metadata: Optional[List[Dict[str, Any]]] = None) -> Dict[str, Any]:
        """Ingest multiple files."""
        results = []
        successful = 0
        failed = 0
        
        for i, file_path in enumerate(file_paths):
            file_metadata = metadata[i] if metadata and i < len(metadata) else None
            result = self.ingest_file(file_path, file_metadata)
            results.append(result)
            
            if result["status"] == "success":
                successful += 1
            else:
                failed += 1
        
        return {
            "status": "completed",
            "total_files": len(file_paths),
            "successful": successful,
            "failed": failed,
            "results": results
        }
    
    def ingest_text(self, text: str, metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Ingest text content directly."""
        try:
            logger.info("Ingesting text content")
            
            # Process text
            processed_docs = self._process_content(text, metadata)
            
            # Store in vector store
            doc_ids = self._store_documents(processed_docs)
            
            return {
                "status": "success",
                "document_ids": doc_ids,
                "processed_count": len(processed_docs)
            }
            
        except Exception as e:
            logger.error(f"Error ingesting text: {e}")
            return {
                "status": "error",
                "error": str(e)
            }
    
    def _extract_file_content(self, file_path: str) -> str:
        """Extract content from file based on extension."""
        file_path = Path(file_path)
        
        if file_path.suffix.lower() == '.txt':
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        elif file_path.suffix.lower() == '.pdf':
            # PDF extraction logic would go here
            # For now, return placeholder
            return f"PDF content from {file_path.name}"
        elif file_path.suffix.lower() in ['.md', '.markdown']:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        else:
            # Try to read as text
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    return f.read()
            except:
                return f"Binary content from {file_path.name}"
    
    def _process_content(self, content: str, metadata: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """Process content into document chunks."""
        # Simple chunking logic - can be enhanced
        chunk_size = 1000
        overlap = 200
        
        chunks = []
        start = 0
        
        while start < len(content):
            end = min(start + chunk_size, len(content))
            chunk_text = content[start:end]
            
            chunk_metadata = metadata.copy() if metadata else {}
            chunk_metadata.update({
                "chunk_index": len(chunks),
                "start_pos": start,
                "end_pos": end
            })
            
            chunks.append({
                "text": chunk_text,
                "metadata": chunk_metadata
            })
            
            start = end - overlap
        
        return chunks
    
    def _store_documents(self, documents: List[Dict[str, Any]]) -> List[str]:
        """Store documents in vector store."""
        # This would integrate with the actual vector store
        # For now, return mock document IDs
        doc_ids = []
        for i, doc in enumerate(documents):
            doc_id = f"doc_{i}_{hash(doc['text']) % 10000}"
            doc_ids.append(doc_id)
        
        logger.info(f"Stored {len(documents)} documents")
        return doc_ids
    
    def delete_documents(self, document_ids: List[str]) -> Dict[str, Any]:
        """Delete documents by IDs."""
        try:
            # This would integrate with the actual vector store
            logger.info(f"Deleting {len(document_ids)} documents")
            
            return {
                "status": "success",
                "deleted_count": len(document_ids),
                "document_ids": document_ids
            }
            
        except Exception as e:
            logger.error(f"Error deleting documents: {e}")
            return {
                "status": "error",
                "error": str(e)
            }
    
    def get_document_stats(self) -> Dict[str, Any]:
        """Get document statistics."""
        return {
            "total_documents": 0,  # Would be actual count
            "vector_store_type": self.config["vector_store"].get("type", "unknown"),
            "embedding_model": self.config["embedding"].get("model", "unknown")
        }
