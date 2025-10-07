# Chat Mode - Basic Chat

**Simple Chat Interface using LLM**

## Quick Start

```bash
# Copy this entire folder to your project
cp -r smarty_doc/modes/chat_mode/ /path/to/your/project/

# Install dependencies
cd /path/to/your/project/chat_mode/
pip install -r requirements.txt

# Run
python -m smarty_doc
```

## Usage

This mode provides basic chat functionality:
- Simple conversation with LLM
- No document context
- Pure LLM interaction

## Configuration

Use any of the existing settings files:
- `settings-local.yaml` - Local models
- `settings-openai.yaml` - OpenAI API
- `settings-ollama.yaml` - Ollama local
- `settings-gemini.yaml` - Google Gemini

## Files Included

- `server/chat/` - Chat endpoints
- `components/` - LLM components
- `settings/` - Configuration
- `utils/` - Utilities
- `requirements.txt` - Dependencies

