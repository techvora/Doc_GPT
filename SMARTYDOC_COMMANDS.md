# SmartyDoc Complete Command Guide

This is the **ONLY** command file you need! Everything is here.

## 🚀 **Quick Start (One Command)**

```bash
# Run SmartyDoc with any setup
./run_smartydoc.sh [profile]
```

**Available profiles:**
- `openai` - OpenAI API
- `gemini` - Google Gemini API  
- `azopenai` - Azure OpenAI API
- `sagemaker` - AWS SageMaker
- `local` - Universal local models (any format)
- `ollama` - Ollama local models

## 📋 **Complete Setup Guide**

### **1. Install Dependencies**

#### **For Local Models (Universal Loader):**
```bash
# Install all dependencies for local models
poetry install --extras "ui llms-universal embeddings-universal vector-stores-qdrant"

# Or with pip
pip install llama-cpp-python onnxruntime torch sentence-transformers transformers
```

#### **For Cloud APIs:**
```bash
# Install cloud API dependencies
poetry install --extras "ui llms-openai llms-gemini llms-azopenai embeddings-openai embeddings-gemini embeddings-azopenai vector-stores-qdrant"
```

#### **For AWS SageMaker:**
```bash
# Install SageMaker dependencies
poetry install --extras "ui llms-sagemaker embeddings-sagemaker vector-stores-qdrant"
```

#### **For Everything (Recommended):**
```bash
# Install everything
poetry install --extras "ui llms-universal embeddings-universal llms-openai llms-gemini llms-azopenai llms-sagemaker llms-ollama embeddings-openai embeddings-gemini embeddings-azopenai embeddings-sagemaker embeddings-ollama vector-stores-qdrant"
```

### **2. Set Up API Keys (For Cloud APIs)**

Create a `.env` file:
```bash
# Create .env file
touch .env
```

Add your API keys to `.env`:
```bash
# OpenAI API
OPENAI_API_KEY=sk-your-openai-api-key-here

# Google Gemini API
GOOGLE_API_KEY=your-google-api-key-here

# Azure OpenAI API
AZ_OPENAI_API_KEY=your-azure-openai-api-key-here
AZ_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZ_OPENAI_LLM_DEPLOYMENT_NAME=your-llm-deployment
AZ_OPENAI_EMBEDDING_DEPLOYMENT_NAME=your-embedding-deployment

# SageMaker Endpoints (if using AWS)
SAGEMAKER_LLM_ENDPOINT=your-llm-endpoint-name
SAGEMAKER_EMBEDDING_ENDPOINT=your-embedding-endpoint-name
AWS_DEFAULT_REGION=us-east-1
```

### **3. Run SmartyDoc**

```bash
# Run with any profile
./run_smartydoc.sh [profile]
```

## 🎯 **Usage Examples**

### **Local Models (Any Format)**

```bash
# 1. Install dependencies
poetry install --extras "ui llms-universal embeddings-universal vector-stores-qdrant"

# 2. Put your models in models/ directory
cp your-model.gguf models/
cp your-embedding-model/ models/

# 3. Run
./run_smartydoc.sh local

# 4. Access at http://localhost:8001
```

**Supported formats:**
- GGUF (.gguf)
- PyTorch (.bin, .safetensors)
- ONNX (.onnx)
- HuggingFace (config.json)
- Sentence Transformers (sentence_bert_config.json)

### **OpenAI API**

```bash
# 1. Install dependencies
poetry install --extras "ui llms-openai embeddings-openai vector-stores-qdrant"

# 2. Set API key
export OPENAI_API_KEY="sk-your-key-here"

# 3. Run
./run_smartydoc.sh openai

# 4. Access at http://localhost:8001
```

### **Google Gemini API**

```bash
# 1. Install dependencies
poetry install --extras "ui llms-gemini embeddings-gemini vector-stores-qdrant"

# 2. Set API key
export GOOGLE_API_KEY="your-key-here"

# 3. Run
./run_smartydoc.sh gemini

# 4. Access at http://localhost:8001
```

### **Azure OpenAI API**

```bash
# 1. Install dependencies
poetry install --extras "ui llms-azopenai embeddings-azopenai vector-stores-qdrant"

# 2. Set API keys
export AZ_OPENAI_API_KEY="your-key-here"
export AZ_OPENAI_ENDPOINT="https://your-resource.openai.azure.com/"
export AZ_OPENAI_LLM_DEPLOYMENT_NAME="your-llm-deployment"
export AZ_OPENAI_EMBEDDING_DEPLOYMENT_NAME="your-embedding-deployment"

# 3. Run
./run_smartydoc.sh azopenai

# 4. Access at http://localhost:8001
```

### **AWS SageMaker**

```bash
# 1. Install dependencies
poetry install --extras "ui llms-sagemaker embeddings-sagemaker vector-stores-qdrant"

# 2. Set up SageMaker endpoints
python3 setup_sagemaker.py

# 3. Set environment variables
export SAGEMAKER_LLM_ENDPOINT="your-llm-endpoint"
export SAGEMAKER_EMBEDDING_ENDPOINT="your-embedding-endpoint"
export AWS_DEFAULT_REGION="us-east-1"

# 4. Run
./run_smartydoc.sh sagemaker

# 5. Access at http://localhost:8001
```

### **Ollama**

```bash
# 1. Install dependencies
poetry install --extras "ui llms-ollama embeddings-ollama vector-stores-qdrant"

# 2. Install Ollama
curl -fsSL https://ollama.ai/install.sh | sh

# 3. Pull models
ollama pull llama3:8b-instruct-q5_K_M
ollama pull nomic-embed-text

# 4. Run
./run_smartydoc.sh ollama

# 5. Access at http://localhost:8001
```

## 🔧 **Advanced Usage**

### **Custom Model with Script**

```bash
# Use any model with the universal script
python3 use_any_model.py --model-path models/your-model.gguf

# With specific embedding model
python3 use_any_model.py --model-path models/llm-model.gguf --embedding-model-path models/embedding-model/

# Force specific types
python3 use_any_model.py --model-path models/model.gguf --model-type gguf --embedding-model-path models/embedding/ --embedding-model-type sentence_transformers
```

### **Direct Commands**

```bash
# Direct command (without script)
PGPT_PROFILES=[profile] python3 -m smarty_doc

# Examples
PGPT_PROFILES=openai python3 -m smarty_doc
PGPT_PROFILES=local python3 -m smarty_doc
PGPT_PROFILES=sagemaker python3 -m smarty_doc
```

## 🛠️ **Troubleshooting**

### **Common Issues:**

#### **"llama-cpp-python not found"**
```bash
pip install llama-cpp-python
```

#### **"onnxruntime not found"**
```bash
pip install onnxruntime
```

#### **"torch not found"**
```bash
pip install torch
```

#### **"sentence-transformers not found"**
```bash
pip install sentence-transformers
```

#### **"boto3 not found"**
```bash
pip install boto3
```

#### **"API key not set"**
```bash
# Set your API key
export OPENAI_API_KEY="sk-your-key-here"
export GOOGLE_API_KEY="your-key-here"
```

#### **"Endpoint not found" (SageMaker)**
```bash
# Check endpoint status
aws sagemaker describe-endpoint --endpoint-name your-endpoint-name

# Create endpoints
python3 setup_sagemaker.py
```

### **Check Installation:**
```bash
# Check if dependencies are installed
python3 -c "import llama_cpp; print('llama-cpp-python: OK')"
python3 -c "import onnxruntime; print('onnxruntime: OK')"
python3 -c "import torch; print('torch: OK')"
python3 -c "import sentence_transformers; print('sentence-transformers: OK')"
python3 -c "import boto3; print('boto3: OK')"
```

## 📁 **File Structure**

```
smarty-doc/
├── run_smartydoc.sh          # Main run script
├── use_any_model.py           # Universal model script
├── setup_sagemaker.py         # SageMaker setup script
├── .env                       # API keys (create this)
├── models/                    # Put your models here
├── settings-local.yaml        # Local models config
├── settings-openai.yaml       # OpenAI config
├── settings-gemini.yaml       # Gemini config
├── settings-sagemaker.yaml    # SageMaker config
└── settings-ollama.yaml       # Ollama config
```

## 🎯 **Quick Reference**

| Use Case | Command | Dependencies |
|----------|---------|--------------|
| **Local Models** | `./run_smartydoc.sh local` | `llama-cpp-python`, `onnxruntime`, `torch`, `sentence-transformers` |
| **OpenAI API** | `./run_smartydoc.sh openai` | None (built-in) |
| **Gemini API** | `./run_smartydoc.sh gemini` | None (built-in) |
| **Azure OpenAI** | `./run_smartydoc.sh azopenai` | None (built-in) |
| **AWS SageMaker** | `./run_smartydoc.sh sagemaker` | `boto3` |
| **Ollama** | `./run_smartydoc.sh ollama` | None (built-in) |

## ✅ **Summary**

**One command to rule them all:**
```bash
./run_smartydoc.sh [profile]
```

**That's it!** 🎉

---

*This file replaces all other MD files. Everything you need is here!*
