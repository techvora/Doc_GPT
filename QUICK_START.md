# SmartyDoc Quick Start

## 🚀 **One Command to Run Everything**

```bash
./run_smartydoc.sh [profile]
```

## 📋 **Complete Guide**

**Everything you need is in one file:**
👉 **[SMARTYDOC_COMMANDS.md](SMARTYDOC_COMMANDS.md)** 👈

## 🎯 **Quick Examples**

### **Local Models (Any Format):**
```bash
# Install dependencies
poetry install --extras "ui llms-universal embeddings-universal vector-stores-qdrant"

# Put your models in models/ directory
cp your-model.gguf models/

# Run
./run_smartydoc.sh local
```

### **OpenAI API:**
```bash
# Set API key
export OPENAI_API_KEY="sk-your-key-here"

# Run
./run_smartydoc.sh openai
```

### **Google Gemini API:**
```bash
# Set API key
export GOOGLE_API_KEY="your-key-here"

# Run
./run_smartydoc.sh gemini
```

## 📖 **Available Profiles**

- `openai` - OpenAI API
- `gemini` - Google Gemini API  
- `azopenai` - Azure OpenAI API
- `sagemaker` - AWS SageMaker
- `local` - Universal local models (any format)
- `ollama` - Ollama local models

## 🔧 **Access**

After running, access SmartyDoc at: **http://localhost:8001**

---

**For complete instructions, see [SMARTYDOC_COMMANDS.md](SMARTYDOC_COMMANDS.md)**
