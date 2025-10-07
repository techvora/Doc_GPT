# Summarize Mode - Document Summarization

**Document Summarization using LLM**

## Quick Start

```bash
# Copy this entire folder to your project
cp -r smarty_doc/modes/summarize_mode/ /path/to/your/project/

# Install dependencies
cd /path/to/your/project/summarize_mode/
pip install -r requirements.txt

# Run
python -m smarty_doc
```

## Usage

This mode provides document summarization functionality:
- Document ingestion
- LLM-based summarization
- Multiple summarization strategies
- Batch processing

## Configuration

Use any of the existing settings files:
- `settings-local.yaml` - Local models
- `settings-openai.yaml` - OpenAI API
- `settings-ollama.yaml` - Ollama local
- `settings-gemini.yaml` - Google Gemini

## Files Included

- `server/recipes/summarize/` - Summarization logic
- `components/` - LLM, embedding, vector store
- `settings/` - Configuration
- `utils/` - Utilities
- `requirements.txt` - Dependencies

