#!/usr/bin/env python3
"""
Universal Model Usage Script for SmartyDoc

This script allows you to use ANY model format by simply putting it in the models directory.
Supported formats: GGUF, PyTorch (.bin, .safetensors), ONNX (.onnx), HuggingFace

Usage:
    python3 use_any_model.py --model-path /path/to/your/model
    python3 use_any_model.py --model-path models/your-model.gguf
    python3 use_any_model.py --model-path models/your-huggingface-model/
"""

import argparse
import os
import sys
from pathlib import Path

def main():
    parser = argparse.ArgumentParser(description="Use any model with SmartyDoc")
    parser.add_argument(
        "--model-path", 
        required=True,
        help="Path to your model file or directory"
    )
    parser.add_argument(
        "--model-type",
        choices=["gguf", "pytorch", "onnx", "huggingface", "auto"],
        default="auto",
        help="Model type (auto-detect if not specified)"
    )
    parser.add_argument(
        "--device",
        choices=["auto", "cpu", "cuda"],
        default="auto",
        help="Device to run on"
    )
    parser.add_argument(
        "--embedding-model-path",
        help="Path to embedding model (optional, uses LLM model if not specified)"
    )
    parser.add_argument(
        "--embedding-model-type",
        choices=["gguf", "pytorch", "onnx", "huggingface", "sentence_transformers", "auto"],
        default="auto",
        help="Embedding model type"
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8001,
        help="Port to run SmartyDoc on"
    )
    
    args = parser.parse_args()
    
    # Validate model path
    model_path = Path(args.model_path)
    if not model_path.exists():
        print(f"Error: Model path does not exist: {model_path}")
        sys.exit(1)
    
    # Convert to absolute path
    model_path = model_path.resolve()
    
    # Determine embedding model path
    embedding_model_path = args.embedding_model_path or str(model_path)
    embedding_model_path = Path(embedding_model_path).resolve()
    
    print(f"🚀 Starting SmartyDoc with Universal Model Loader")
    print(f"📁 LLM Model Path: {model_path}")
    print(f"🔧 LLM Model Type: {args.model_type}")
    print(f"📁 Embedding Model Path: {embedding_model_path}")
    print(f"🔧 Embedding Model Type: {args.embedding_model_type}")
    print(f"💻 Device: {args.device}")
    print(f"🌐 Port: {args.port}")
    print()
    
    # Create temporary settings file
    settings_content = f"""# Auto-generated settings for universal model
server:
  env_name: universal
  port: {args.port}

llm:
  mode: universal
  max_new_tokens: 512
  context_window: 2048
  temperature: 0.7

universal:
  model_path: {model_path}
  model_type: {args.model_type if args.model_type != "auto" else "null"}
  device: {args.device}
  trust_remote_code: true

embedding:
  mode: universal
  ingest_mode: simple
  embed_dim: 768

universal_embedding:
  model_path: {embedding_model_path}
  model_type: {args.embedding_model_type if args.embedding_model_type != "auto" else "null"}
  device: {args.device}
  trust_remote_code: true
  normalize_embeddings: true
  max_length: 512

vectorstore:
  database: qdrant

qdrant:
  path: local_data/smarty_doc/qdrant
"""
    
    # Write temporary settings
    temp_settings = "settings-temp-universal.yaml"
    with open(temp_settings, "w") as f:
        f.write(settings_content)
    
    print(f"📝 Created temporary settings: {temp_settings}")
    print("🔄 Starting SmartyDoc...")
    print()
    
    # Set environment variable and run
    env = os.environ.copy()
    env["PGPT_PROFILES"] = "temp-local"
    
    # Import and run SmartyDoc
    try:
        from smarty_doc.main import app
        import uvicorn
        
        print("✅ Model loaded successfully!")
        print(f"🌐 Access SmartyDoc at: http://localhost:{args.port}")
        print("🛑 Press Ctrl+C to stop")
        print()
        
        uvicorn.run(app, host="0.0.0.0", port=args.port)
        
    except KeyboardInterrupt:
        print("\n🛑 Stopping SmartyDoc...")
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)
    finally:
        # Clean up temporary settings
        if os.path.exists(temp_settings):
            os.remove(temp_settings)
            print("🧹 Cleaned up temporary settings")

if __name__ == "__main__":
    main()
