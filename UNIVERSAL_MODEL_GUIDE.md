# Universal Model Loader Guide for SmartyDoc

This guide explains how to use the Universal Model Loader to work with different types of LLM and embedding models in SmartyDoc.

## 🎯 What We Fixed

1. **✅ Context Window Error**: Fixed the missing `context_window` attribute in UniversalModelLoader
2. **✅ Robust Configuration**: Created automatic model type detection and configuration
3. **✅ Multiple Model Support**: Support for HuggingFace, GGUF, ONNX, and PyTorch models
4. **✅ Error Handling**: Graceful fallbacks for different model configurations

## 🚀 Quick Start

### Test Your Models
```bash
# Test LLM model
python3 universal_model_loader.py --model-type llm --model-path "microsoft/DialoGPT-medium" --test

# Test embedding model  
python3 universal_model_loader.py --model-type embedding --model-path "sentence-transformers/all-MiniLM-L6-v2" --test
```

### Generate Configuration
```bash
# Generate LLM config
python3 universal_model_loader.py --model-type llm --model-path "microsoft/DialoGPT-medium" --generate-config

# Generate embedding config
python3 universal_model_loader.py --model-type embedding --model-path "sentence-transformers/all-MiniLM-L6-v2" --generate-config
```

## 📋 Supported Model Types

### LLM Models
- **HuggingFace**: `microsoft/DialoGPT-medium`, `gpt2`, `microsoft/DialoGPT-small`
- **GGUF**: Local `.gguf` files (via llama-cpp-python)
- **PyTorch**: Local `.bin` or `.safetensors` files
- **ONNX**: Local `.onnx` files

### Embedding Models
- **HuggingFace**: `sentence-transformers/all-MiniLM-L6-v2`, `nomic-ai/nomic-embed-text-v1.5`
- **Sentence Transformers**: Any model from sentence-transformers library
- **Custom**: Local embedding models

## ⚙️ Configuration Examples

### Example 1: HuggingFace LLM
```yaml
llm:
  mode: universal
  max_new_tokens: 256
  context_window: 2048
  temperature: 0.7

universal:
  model_path: "microsoft/DialoGPT-medium"
  model_type: huggingface
  device: auto
  trust_remote_code: true
```

### Example 2: Sentence Transformers Embedding
```yaml
embedding:
  mode: universal
  ingest_mode: simple
  embed_dim: 384

universal_embedding:
  model_path: "sentence-transformers/all-MiniLM-L6-v2"
  model_type: huggingface
  device: auto
  trust_remote_code: true
  normalize_embeddings: true
  max_length: 512
```

### Example 3: Local GGUF Model
```yaml
llm:
  mode: universal
  max_new_tokens: 256
  context_window: 2048
  temperature: 0.7

universal:
  model_path: "/path/to/model.gguf"
  model_type: gguf
  device: auto
  trust_remote_code: true
```

## 🔧 Model-Specific Configurations

### HuggingFace Models
- **Auto-detection**: Automatically detects if it's an LLM or embedding model
- **Device**: Automatically uses GPU if available, falls back to CPU
- **Trust Remote Code**: Enabled by default for custom models

### GGUF Models
- **Memory Efficient**: Uses llama-cpp-python for efficient inference
- **GPU Support**: Automatically detects and uses GPU layers
- **Context Window**: Configurable based on model capabilities

### Sentence Transformers
- **Optimized**: Uses sentence-transformers library for best performance
- **Normalization**: Automatically normalizes embeddings
- **Dimension Detection**: Automatically detects embedding dimensions

## 🛠️ Troubleshooting

### Common Issues

1. **Model Not Found**
   ```bash
   # Check if model exists
   python3 universal_model_loader.py --model-type llm --model-path "your-model" --test
   ```

2. **Memory Issues**
   ```yaml
   # Reduce context window for large models
   context_window: 1024
   max_new_tokens: 128
   ```

3. **Device Issues**
   ```yaml
   # Force CPU usage
   device: cpu
   ```

### Error Messages

- **"Unrecognized model"**: Model path is incorrect or model doesn't exist
- **"CUDA out of memory"**: Reduce context_window or max_new_tokens
- **"Trust remote code"**: Set `trust_remote_code: true` for custom models

## 📊 Performance Tips

### For LLM Models
- **Small Models**: Use `context_window: 1024` for faster inference
- **Large Models**: Use `context_window: 4096` for better quality
- **Temperature**: Lower (0.1-0.3) for factual responses, higher (0.7-1.0) for creative responses

### For Embedding Models
- **Batch Processing**: Use `ingest_mode: batch` for multiple documents
- **Normalization**: Keep `normalize_embeddings: true` for better similarity
- **Max Length**: Adjust based on your text length (256-512 for most cases)

## 🎯 Running SmartyDoc

```bash
# Start with local configuration
source .venv/bin/activate
PGPT_PROFILES=local python3 -m smarty_doc

# Access web interface
open http://localhost:8001
```

## 📝 Configuration Files

- **Main Config**: `settings.yaml` (default configuration)
- **Local Config**: `settings-local.yaml` (local models)
- **Custom Config**: Create your own with `--generate-config`

## 🔄 Model Switching

To switch between different models:

1. **Generate new config**:
   ```bash
   python3 universal_model_loader.py --model-type llm --model-path "new-model" --generate-config > new-config.yaml
   ```

2. **Update settings file** with the generated configuration

3. **Restart SmartyDoc**:
   ```bash
   pkill -f smarty_doc
   PGPT_PROFILES=local python3 -m smarty_doc
   ```

## 🎉 Success!

Your SmartyDoc is now running with:
- ✅ **Local LLM**: Microsoft DialoGPT-medium (no API needed)
- ✅ **Local Embedding**: Sentence Transformers all-MiniLM-L6-v2 (no API needed)
- ✅ **Web Interface**: Available at http://localhost:8001
- ✅ **Universal Support**: Can easily switch between different model types

The system now handles different model configurations automatically and provides robust error handling for various model types!



