# SmartyDoc - Modular AI Components

**Zero-Code-Complexity AI Components for Local and API Usage**

SmartyDoc provides modular, copy-paste-ready AI components that work seamlessly with both local models and third-party APIs. Simply change the configuration to switch between providers - no code changes required!

[![Tests](https://github.com/zylon-ai/smarty-doc/actions/workflows/tests.yml/badge.svg)](https://github.com/zylon-ai/smarty-doc/actions/workflows/tests.yml?query=branch%3Amain)
[![Website](https://img.shields.io/website?up_message=check%20it&down_message=down&url=https%3A%2F%2Fdocs.smartydoc.dev%2F&label=Documentation)](https://docs.smartydoc.dev/)
[![Discord](https://img.shields.io/discord/1164200432894234644?logo=discord&label=SmartyDoc)](https://discord.gg/bK6mRVpErU)

## 🎯 **Key Features**

- **🔄 Zero Code Complexity**: Same code works for both local and API
- **📦 Copy-Paste Ready**: Self-contained components with shared core
- **⚙️ Config-Only Switching**: Change config, not code
- **🏠 Local Models**: GGUF, PyTorch, ONNX support
- **🌐 API Integration**: OpenAI, Gemini, Azure, Anthropic
- **🔀 Mixed Usage**: Combine local and API providers
- **📚 Multiple Modes**: RAG, Search, Chat, Summarize
- **🧹 Clean Architecture**: Organized folders, shared core services

## 🚀 **Quick Start**

### 1. **Choose Your Mode**
```bash
# Copy the mode you need + shared core
cp -r smarty_doc/modes/rag_mode/ /path/to/your/project/
cp -r smarty_doc/core/ /path/to/your/project/
```

### 2. **Install Dependencies**
```bash
cd /path/to/your/project/rag_mode/
pip install -r requirements.txt
```

### 3. **Configure (No Code Changes!)**
```bash
# For local models
cp config/settings-local.yaml /path/to/your/project/

# For API usage
cp config/settings-openai.yaml /path/to/your/project/

# For Ollama
cp config/settings-ollama.yaml /path/to/your/project/
```

### 4. **Run**
```bash
python rag_service.py
```

## 📁 **Project Structure**

```
smarty_doc/
├── 📁 modes/                          # Mode Components
│   ├── rag_mode/                      # Document Query (RAG)
│   │   ├── rag_service.py             # Uses shared core services
│   │   ├── ingest_*.py                # Original ingest files
│   │   ├── requirements.txt           # Dependencies
│   │   └── README.md                  # Usage guide
│   │
│   ├── chat_mode/                     # Basic Chat
│   ├── search_mode/                   # Document Search Only
│   └── summarize_mode/                # Document Summarization
│
├── 📁 core/                           # Shared Core (DRY Architecture)
│   ├── services/                      # Shared services
│   │   ├── base_service.py            # Base service class
│   │   ├── ingest_service.py          # Shared ingest logic
│   │   ├── llm_service.py            # Shared LLM logic
│   │   ├── embedding_service.py      # Shared embedding logic
│   │   └── vector_store_service.py   # Shared vector store logic
│   │
│   ├── components/                    # Shared components
│   │   ├── embedding/                 # Embedding components
│   │   ├── ingest/                    # Ingest components
│   │   ├── llm/                       # LLM components
│   │   ├── node_store/                # Node store components
│   │   └── vector_store/              # Vector store components
│   │
│   ├── settings/                      # Shared settings
│   ├── utils/                         # Shared utilities
│   ├── constants.py                   # Shared constants
│   ├── di.py                          # Shared dependency injection
│   └── paths.py                       # Shared paths
│
├── 📁 config/                         # Configuration Files
│   ├── settings.yaml                 # Main settings
│   ├── settings-local.yaml           # Local models
│   ├── settings-openai.yaml          # OpenAI API
│   ├── settings-ollama.yaml          # Ollama local
│   ├── settings-gemini.yaml          # Google Gemini
│   ├── settings-docker.yaml          # Docker config
│   ├── settings-azopenai.yaml        # Azure OpenAI
│   ├── settings-sagemaker.yaml       # AWS SageMaker
│   ├── settings-vllm.yaml            # vLLM
│   └── settings-ollama-pg.yaml      # Ollama+PostgreSQL
│
├── 📁 scripts/                        # Executable Scripts
│   ├── run_smartydoc.sh              # Main run script
│   ├── start_smartydoc.sh            # Start script
│   ├── setup_ollama.sh               # Ollama setup
│   ├── extract_openapi.py            # API extraction
│   ├── ingest_folder.py              # Folder ingestion
│   └── utils.py                       # Script utilities
│
├── 📁 docs/                           # Documentation
│   ├── QUICK_START.md                # Quick start guide
│   ├── REACT_UI_SETUP.md             # UI setup guide
│   ├── SMARTYDOC_COMMANDS.md         # Command reference
│   ├── UNIVERSAL_MODEL_GUIDE.md      # Model guide
│   └── CITATION.cff                  # Citation file
│
├── 📁 frontend/                       # React UI
├── 📁 tests/                          # Test files
├── 📁 local_data/                     # Data storage
│
├── README.md                          # This file
├── pyproject.toml                     # Python project config
├── poetry.lock                        # Dependencies lock
├── LICENSE                            # Project license
├── Makefile                           # Build automation
├── docker-compose.yaml               # Docker orchestration
├── Dockerfile.llamacpp-cpu           # CPU Docker image
└── Dockerfile.ollama                 # Ollama Docker image
```

## 🎯 **Available Modes**

### **1. RAG Mode** - Document Query
**Use Case**: Ask questions about your documents
```python
from rag_mode import RAGService

rag = RAGService("config/settings-local.yaml")  # or settings-openai.yaml
rag.ingest_documents(["doc1.pdf", "doc2.txt"])
result = rag.query_documents("What is AI?")
print(result["answer"])
```

### **2. Search Mode** - Document Search Only
**Use Case**: Find relevant documents without LLM
```python
from search_mode import SearchService

search = SearchService("config/settings-local.yaml")
results = search.search_documents("AI machine learning")
for result in results:
    print(f"Score: {result['score']}, Text: {result['text'][:100]}...")
```

### **3. Chat Mode** - Basic Chat
**Use Case**: Pure LLM conversation
```python
from chat_mode import ChatService

chat = ChatService("config/settings-openai.yaml")
response = chat.chat("Hello, how are you?")
print(response)
```

### **4. Summarize Mode** - Document Summarization
**Use Case**: Summarize long documents
```python
from summarize_mode import SummarizeService

summarize = SummarizeService("config/settings-mixed.yaml")
summary = summarize.summarize_document("long_document.pdf")
print(summary)
```

## ⚙️ **Configuration Examples**

### **Local Configuration**
```yaml
# config/settings-local.yaml
llm:
  model_path: "models/llm/llama-3.1-8b-instruct.gguf"
  type: "gguf"
  context_window: 4096
  max_tokens: 256
  temperature: 0.7

embedding:
  model_path: "models/embedding/all-MiniLM-L6-v2"
  type: "sentence-transformers"
  device: "auto"

vector_store:
  type: "chromadb"
  path: "data/chroma"
  collection_name: "smarty_doc"
```

### **API Configuration**
```yaml
# config/settings-openai.yaml
llm:
  provider: "openai"
  api_key: "${OPENAI_API_KEY}"
  model: "gpt-3.5-turbo"
  max_tokens: 256
  temperature: 0.7

embedding:
  provider: "openai"
  api_key: "${OPENAI_API_KEY}"
  model: "text-embedding-ada-002"

vector_store:
  type: "chromadb"
  path: "data/chroma"
  collection_name: "smarty_doc"
```

### **Mixed Configuration**
```yaml
# config/settings-mixed.yaml
llm:
  provider: "openai"          # API for better performance
  api_key: "${OPENAI_API_KEY}"
  model: "gpt-3.5-turbo"

embedding:
  model_path: "models/embedding/all-MiniLM-L6-v2"  # Local for privacy
  type: "sentence-transformers"

vector_store:
  type: "chromadb"           # Local for data control
  path: "data/chroma"
```

## 🏠 **Local Model Setup**

### **Recommended Models**

#### **LLM Models (Best Quality)**
| Model                     | Size   | Quality    | Use Case                |
|---------------------------|--------|------------|-------------------------|
| **Llama 3.1 8B Instruct** | ~4.7GB | ⭐⭐⭐⭐⭐ | General purpose, coding |
| **Llama 3.1 7B Instruct** | ~4.1GB | ⭐⭐⭐⭐⭐ | General purpose         |
| **Mistral 7B Instruct**   | ~4.1GB | ⭐⭐⭐⭐   | General purpose         |
| **CodeLlama 7B Instruct** | ~3.8GB | ⭐⭐⭐⭐   | Code generation         |

#### **Embedding Models (Best Performance)**
| Model                      | Size   | Quality    | Speed  |
|----------------------------|--------|------------|--------|
| **all-MiniLM-L6-v2**       | ~80MB  | ⭐⭐⭐⭐   | Fast   |
| **all-mpnet-base-v2**      | ~420MB | ⭐⭐⭐⭐⭐ | Medium |
| **BAAI/bge-small-en-v1.5** | ~130MB | ⭐⭐⭐⭐   | Fast   |
| **BAAI/bge-base-en-v1.5**  | ~440MB | ⭐⭐⭐⭐⭐ | Medium |

### **Model Download**
```bash
# Create directories
mkdir -p models/llm models/embedding

# Download LLM (GGUF format)
wget -O models/llm/llama-3.1-8b-instruct.gguf \
  "https://huggingface.co/TheBloke/Llama-3.1-8B-Instruct-GGUF/resolve/main/llama-3.1-8b-instruct-q4_k_m.gguf"

# Download Embedding
python -c "
from sentence_transformers import SentenceTransformer
model = SentenceTransformer('all-MiniLM-L6-v2')
model.save('models/embedding/all-MiniLM-L6-v2')
print('✅ Models downloaded!')
"
```

## 🌐 **API Provider Setup**

### **Environment Variables**
```bash
# Add to your .bashrc or .zshrc
export OPENAI_API_KEY="sk-your-key-here"
export GEMINI_API_KEY="your-key-here"
export AZURE_OPENAI_API_KEY="your-key-here"
export AZURE_OPENAI_ENDPOINT="https://your-resource.openai.azure.com/"
export ANTHROPIC_API_KEY="your-key-here"
export PINECONE_API_KEY="your-key-here"
```

### **API Provider Comparison**

| Provider         | Cost   | Speed  | Quality    | Best For        |
|------------------|--------|--------|------------|-----------------|
| **OpenAI**       | Medium | Fast   | ⭐⭐⭐⭐⭐ | General purpose |
| **Gemini**       | Low    | Fast   | ⭐⭐⭐⭐   | Multimodal      |
| **Azure OpenAI** | Medium | Fast   | ⭐⭐⭐⭐⭐ | Enterprise      |
| **Anthropic**    | High   | Medium | ⭐⭐⭐⭐⭐ | Long context    |

## 🔧 **Usage Examples**

### **1. Copy-Paste Usage**
```bash
# Copy RAG mode + shared core to new project
cp -r smarty_doc/modes/rag_mode/ /path/to/new_project/
cp -r smarty_doc/core/ /path/to/new_project/
cp config/settings-local.yaml /path/to/new_project/

# Install and run
cd /path/to/new_project/rag_mode/
pip install -r requirements.txt
python rag_service.py
```

### **2. Mixed Provider Usage**
```python
# Local LLM + API Embedding
config = {
    "llm": {
        "model_path": "models/llm/llama-3.1-8b-instruct.gguf",
        "type": "gguf"
    },
    "embedding": {
        "provider": "openai",
        "api_key": "sk-...",
        "model": "text-embedding-ada-002"
    }
}

rag = RAGService(config)
```

### **3. FastAPI Integration**
```python
from fastapi import FastAPI
from rag_mode import create_rag_router

app = FastAPI()
app.include_router(create_rag_router("config/settings-openai.yaml"))

# Run: uvicorn main:app --reload
```

### **4. HTTP API Usage**
```bash
# Ingest documents
curl -X POST "http://localhost:8001/rag/ingest" \
  -H "Content-Type: application/json" \
  -d '{"documents": ["AI is intelligence demonstrated by machines."]}'

# Query documents
curl -X POST "http://localhost:8001/rag/query" \
  -H "Content-Type: application/json" \
  -d '{"question": "What is AI?", "top_k": 5}'
```

## 📊 **Performance Comparison**

| Setup | Speed | Cost | Privacy | Quality |
|-------|-------|------|---------|---------|
| **Local** | Medium | Free | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ |
| **API** | Fast | Paid | ⭐⭐ | ⭐⭐⭐⭐⭐ |
| **Mixed** | Fast | Low | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |

## 🏗️ **Architecture Benefits**

### **🔄 DRY Principle (Don't Repeat Yourself)**
- **Shared Core Services**: Common logic in `core/services/`
- **No Code Duplication**: All modes use the same base services
- **Single Source of Truth**: Update core once, affects all modes

### **📦 Modular Design**
- **Self-Contained Modes**: Each mode can be copied independently
- **Shared Dependencies**: Core components reduce package size
- **Clean Separation**: Clear boundaries between modes and core

### **⚙️ Configuration-Driven**
- **Zero Code Changes**: Switch providers via config only
- **Environment Variables**: Secure API key management
- **Multiple Configs**: Different setups for different use cases

## 🚨 **Troubleshooting**

### **Common Issues**

1. **Model Not Found**
   ```bash
   # Check model path
   ls -la models/llm/
   ls -la models/embedding/
   ```

2. **API Key Issues**
   ```bash
   # Check environment variables
   echo $OPENAI_API_KEY
   echo $GEMINI_API_KEY
   ```

3. **Dependencies Missing**
   ```bash
   # Install all dependencies
   pip install -r requirements.txt
   ```

4. **Memory Issues**
   ```bash
   # Use smaller models or reduce context window
   # For GGUF: use q4_k_m instead of q8_0
   ```

5. **Slow Performance**
   ```bash
   # Use GPU acceleration
   pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
   
   # Or use API for better performance
   cp config/settings-openai.yaml config/settings-local.yaml
   ```

## 📖 **Documentation**

- **[Quick Start Guide](docs/QUICK_START.md)** - Get started quickly
- **[React UI Setup](docs/REACT_UI_SETUP.md)** - Frontend setup
- **[Command Reference](docs/SMARTYDOC_COMMANDS.md)** - All commands
- **[Model Guide](docs/UNIVERSAL_MODEL_GUIDE.md)** - Model recommendations
- **[RAG Mode Guide](smarty_doc/modes/rag_mode/README.md)** - Document query setup
- **[Chat Mode Guide](smarty_doc/modes/chat_mode/README.md)** - Basic chat setup
- **[Search Mode Guide](smarty_doc/modes/search_mode/README.md)** - Document search setup
- **[Summarize Mode Guide](smarty_doc/modes/summarize_mode/README.md)** - Document summarization

## 🤝 **Contributing**

1. Fork the repository
2. Create a feature branch
3. Add your mode component or improve core services
4. Update documentation
5. Submit a pull request

## 📄 **License**

Apache 2.0 License - see [LICENSE](LICENSE) file.

## 🆘 **Support**

- **Issues**: [GitHub Issues](https://github.com/zylon-ai/smarty-doc/issues)
- **Discussions**: [GitHub Discussions](https://github.com/zylon-ai/smarty-doc/discussions)
- **Discord**: [Join our community](https://discord.gg/bK6mRVpErU)

---

**SmartyDoc** - Making AI accessible, modular, and easy to use! 🚀
