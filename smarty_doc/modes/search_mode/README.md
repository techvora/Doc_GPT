# Search Mode - Document Search

**Document Search without LLM**

## Quick Start

```bash
# Copy this entire folder to your project
cp -r smarty_doc/modes/search_mode/ /path/to/your/project/

# Install dependencies
cd /path/to/your/project/search_mode/
pip install -r requirements.txt

# Run
python -m smarty_doc
```

## Usage

This mode provides document search functionality:
- Document ingestion
- Vector search
- No LLM generation
- Pure search results

## Configuration

Use any of the existing settings files:
- `settings-local.yaml` - Local models
- `settings-openai.yaml` - OpenAI API
- `settings-ollama.yaml` - Ollama local
- `settings-gemini.yaml` - Google Gemini

## Files Included

- `server/chunks/` - Document chunks/search
- `components/` - Embedding, vector store
- `settings/` - Configuration
- `utils/` - Utilities
- `requirements.txt` - Dependencies

