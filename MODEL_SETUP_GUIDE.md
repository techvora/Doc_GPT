# 🚀 SmartyDoc Model Setup Guide

## 📁 Model Directory Structure

```
models/
├── llm/                    # Large Language Models
│   ├── gpt2/              # OpenAI GPT-2 models
│   ├── llama3.1-8b/       # Meta Llama models
│   ├── mistral-7b/        # Mistral models
│   └── custom/            # Your custom models
├── embedding/             # Embedding models
│   ├── nomic-embed-text/  # Nomic embedding models
│   └── sentence-transformers/ # HuggingFace embeddings
└── custom/                # Any other model formats
    ├── gguf/              # GGUF files
    ├── onnx/              # ONNX models
    └── pytorch/           # PyTorch models
```

## 🤖 Supported Model Types

### ✅ OpenAI Open Source Models

#### GPT-2 Series (All Sizes)
```bash
# Download GPT-2 models
cd models/llm/
git clone https://huggingface.co/gpt2
git clone https://huggingface.co/gpt2-medium
git clone https://huggingface.co/gpt2-large
git clone https://huggingface.co/gpt2-xl
```

#### Whisper (Speech-to-Text)
```bash
cd models/custom/
git clone https://huggingface.co/openai/whisper-base
git clone https://huggingface.co/openai/whisper-small
git clone https://huggingface.co/openai/whisper-medium
git clone https://huggingface.co/openai/whisper-large
```

#### CLIP (Vision-Language)
```bash
cd models/custom/
git clone https://huggingface.co/openai/clip-vit-base-patch32
git clone https://huggingface.co/openai/clip-vit-large-patch14
```

### ✅ Other Popular Open Source Models

#### Meta Llama Series
```bash
cd models/llm/
# Llama 3.1 8B
git clone https://huggingface.co/meta-llama/Llama-3.1-8B-Instruct
# Llama 3.1 70B
git clone https://huggingface.co/meta-llama/Llama-3.1-70B-Instruct
```

#### Mistral Models
```bash
cd models/llm/
git clone https://huggingface.co/mistralai/Mistral-7B-Instruct-v0.2
git clone https://huggingface.co/mistralai/Mixtral-8x7B-Instruct-v0.1
```

#### Microsoft Phi-3
```bash
cd models/llm/
git clone https://huggingface.co/microsoft/Phi-3-mini-4k-instruct
git clone https://huggingface.co/microsoft/Phi-3-medium-4k-instruct
```

#### Google Gemma
```bash
cd models/llm/
git clone https://huggingface.co/google/gemma-2-2b-it
git clone https://huggingface.co/google/gemma-2-9b-it
```

## 🔧 Configuration Examples

### Using GPT-2 with Universal Loader

Create `config/settings-gpt2.yaml`:
```yaml
server:
  env_name: ${APP_ENV:gpt2}

llm:
  mode: universal
  max_new_tokens: 512
  context_window: 1024
  temperature: 0.7

universal:
  model_path: "./models/llm/gpt2"
  model_type: "huggingface"
  device: "auto"
  trust_remote_code: true
  prompt_style: "gpt2"

embedding:
  mode: ollama

vectorstore:
  database: qdrant

qdrant:
  path: local_data/smarty_doc/qdrant
```

### Using Llama 3.1 with Universal Loader

Create `config/settings-llama31.yaml`:
```yaml
server:
  env_name: ${APP_ENV:llama31}

llm:
  mode: universal
  max_new_tokens: 1024
  context_window: 4096
  temperature: 0.7

universal:
  model_path: "./models/llm/Llama-3.1-8B-Instruct"
  model_type: "huggingface"
  device: "auto"
  trust_remote_code: true
  prompt_style: "llama2"

embedding:
  mode: ollama

vectorstore:
  database: qdrant

qdrant:
  path: local_data/smarty_doc/qdrant
```

### Using GGUF Models

Create `config/settings-gguf.yaml`:
```yaml
server:
  env_name: ${APP_ENV:gguf}

llm:
  mode: universal
  max_new_tokens: 1024
  context_window: 4096
  temperature: 0.7

universal:
  model_path: "./models/custom/gguf/llama3.1-8b-instruct.Q5_K_M.gguf"
  model_type: "gguf"
  device: "auto"

embedding:
  mode: ollama

vectorstore:
  database: qdrant

qdrant:
  path: local_data/smarty_doc/qdrant
```

## 🚀 Running with Different Models

### Switch to GPT-2
```bash
export PGPT_PROFILES=gpt2
python3 -m smarty_doc
```

### Switch to Llama 3.1
```bash
export PGPT_PROFILES=llama31
python3 -m smarty_doc
```

### Switch to GGUF Model
```bash
export PGPT_PROFILES=gguf
python3 -m smarty_doc
```

## 📊 Model Size Recommendations

### 💻 For CPU (8GB RAM)
- **GPT-2 Medium:** ~1.5GB
- **Phi-3 Mini:** ~2.2GB
- **Llama 3.1 8B Q4_0:** ~4.5GB

### 🖥️ For GPU (16GB VRAM)
- **GPT-2 XL:** ~6GB
- **Llama 3.1 8B Q5_K_M:** ~5.7GB
- **Mistral 7B Q5_K_M:** ~5GB

### 🚀 For High-End GPU (24GB+ VRAM)
- **Llama 3.1 70B Q4_0:** ~40GB
- **Mixtral 8x7B Q4_0:** ~45GB
- **Any unquantized model**

## 🎯 Quick Start Examples

### 1. Download GPT-2 Medium
```bash
cd models/llm/
git clone https://huggingface.co/gpt2-medium
```

### 2. Create GPT-2 Config
```bash
cp config/settings-local.yaml config/settings-gpt2.yaml
# Edit the config to use universal mode with GPT-2 path
```

### 3. Run with GPT-2
```bash
export PGPT_PROFILES=gpt2
python3 -m smarty_doc
```

### 4. Test GPT-2
```bash
curl -X POST http://localhost:8001/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"messages": [{"role": "user", "content": "Hello GPT-2!"}]}'
```

## 🔍 Model Detection

The Universal Model Loader automatically detects:
- **Model Type:** GGUF, PyTorch, ONNX, HuggingFace
- **Prompt Style:** GPT-2, Llama2, Mistral, etc.
- **Quantization:** 8-bit, 4-bit support
- **Device:** CPU/GPU optimization

## 📝 Notes

- **Ollama Models:** Stored in `~/.ollama/models/`
- **HuggingFace Models:** Stored in `models/llm/`
- **Custom Models:** Stored in `models/custom/`
- **Auto-Detection:** Works for most model formats
- **Zero Code Changes:** Just update config files

