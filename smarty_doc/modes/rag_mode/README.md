# RAG Mode - Document Query

**Retrieval Augmented Generation for Document Question Answering**

## Quick Start

```bash
# Copy this entire folder to your project
cp -r smarty_doc/modes/rag_mode/ /path/to/your/project/
cp -r smarty_doc/core/ /path/to/your/project/

# Install dependencies
cd /path/to/your/project/rag_mode/
pip install -r requirements.txt

# Run
python rag_service.py
```

## Usage

This mode provides RAG functionality using shared core components:
- Document ingestion (shared IngestService)
- Vector search (shared VectorStoreService)
- LLM-based question answering (shared LLMService)
- Chat with documents

## Configuration

Use any of the existing settings files:
- `settings-local.yaml` - Local models
- `settings-openai.yaml` - OpenAI API
- `settings-ollama.yaml` - Ollama local
- `settings-gemini.yaml` - Google Gemini

## Files Included

- `rag_service.py` - Main RAG service using shared core
- `ingest_*.py` - Original ingest files (for reference)
- `requirements.txt` - Dependencies
- `README.md` - This file

## Shared Core Components

- `../core/services/` - Shared services (IngestService, LLMService, etc.)
- `../core/components/` - Shared components (LLM, embedding, vector store)
- `../core/settings/` - Shared configuration
- `../core/utils/` - Shared utilities