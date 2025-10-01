#!/usr/bin/env python3
"""
Universal Model Loader Script for SmartyDoc

This script provides a robust way to load and test different types of models
(LLM and Embedding) with automatic configuration detection and fallback handling.

Usage:
    python universal_model_loader.py --model-type llm --model-path "microsoft/DialoGPT-medium"
    python universal_model_loader.py --model-type embedding --model-path "sentence-transformers/all-MiniLM-L6-v2"
"""

import argparse
import logging
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

import torch
import numpy as np

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class UniversalModelDetector:
    """Detects model type and provides appropriate configuration."""
    
    @staticmethod
    def detect_model_type(model_path: str) -> str:
        """Auto-detect model type based on path or content."""
        path = Path(model_path)
        
        # If it's a HuggingFace model name (contains /)
        if "/" in model_path and not path.exists():
            return "huggingface"
        
        # If it's a local path
        if path.exists():
            if path.is_file():
                if path.suffix == ".gguf":
                    return "gguf"
                elif path.suffix == ".onnx":
                    return "onnx"
                elif path.suffix in [".bin", ".safetensors"]:
                    return "pytorch"
            elif path.is_dir():
                # Check for common model files
                if (path / "config.json").exists():
                    return "huggingface"
                elif any(path.glob("*.gguf")):
                    return "gguf"
                elif any(path.glob("*.onnx")):
                    return "onnx"
        
        return "unknown"
    
    @staticmethod
    def get_model_config(model_type: str, model_path: str) -> Dict[str, Any]:
        """Get appropriate configuration for different model types."""
        
        base_config = {
            "model_path": model_path,
            "model_type": model_type,
            "device": "auto",
            "trust_remote_code": True
        }
        
        if model_type == "huggingface":
            # HuggingFace models - check if it's an embedding model
            if any(keyword in model_path.lower() for keyword in 
                   ["embed", "sentence", "mini", "bert", "roberta"]):
                return {
                    **base_config,
                    "embed_dim": 384,  # Default for most embedding models
                    "normalize_embeddings": True,
                    "max_length": 512
                }
            else:
                # LLM model
                return {
                    **base_config,
                    "max_new_tokens": 256,
                    "context_window": 2048,
                    "temperature": 0.7
                }
        
        elif model_type == "gguf":
            return {
                **base_config,
                "max_new_tokens": 256,
                "context_window": 2048,
                "temperature": 0.7
            }
        
        elif model_type == "onnx":
            return {
                **base_config,
                "max_new_tokens": 256,
                "context_window": 2048,
                "temperature": 0.7
            }
        
        else:
            # Default configuration
            return {
                **base_config,
                "max_new_tokens": 256,
                "context_window": 2048,
                "temperature": 0.7,
                "embed_dim": 384,
                "normalize_embeddings": True,
                "max_length": 512
            }


class ModelTester:
    """Test different model types and configurations."""
    
    def __init__(self):
        self.test_text = "Hello, how are you today?"
    
    def test_llm_model(self, model_path: str, model_type: str = None) -> bool:
        """Test loading an LLM model."""
        try:
            logger.info(f"Testing LLM model: {model_path}")
            
            if model_type is None:
                model_type = UniversalModelDetector.detect_model_type(model_path)
            
            config = UniversalModelDetector.get_model_config(model_type, model_path)
            
            if model_type == "huggingface":
                return self._test_huggingface_llm(config)
            elif model_type == "gguf":
                return self._test_gguf_llm(config)
            else:
                logger.warning(f"LLM model type {model_type} not supported yet")
                return False
                
        except Exception as e:
            logger.error(f"Error testing LLM model: {e}")
            return False
    
    def test_embedding_model(self, model_path: str, model_type: str = None) -> bool:
        """Test loading an embedding model."""
        try:
            logger.info(f"Testing embedding model: {model_path}")
            
            if model_type is None:
                model_type = UniversalModelDetector.detect_model_type(model_path)
            
            config = UniversalModelDetector.get_model_config(model_type, model_path)
            
            if model_type == "huggingface":
                return self._test_huggingface_embedding(config)
            else:
                logger.warning(f"Embedding model type {model_type} not supported yet")
                return False
                
        except Exception as e:
            logger.error(f"Error testing embedding model: {e}")
            return False
    
    def _test_huggingface_llm(self, config: Dict[str, Any]) -> bool:
        """Test HuggingFace LLM model."""
        try:
            from transformers import AutoTokenizer, AutoModelForCausalLM
            
            logger.info("Loading HuggingFace LLM model...")
            tokenizer = AutoTokenizer.from_pretrained(
                config["model_path"],
                trust_remote_code=config["trust_remote_code"]
            )
            
            model = AutoModelForCausalLM.from_pretrained(
                config["model_path"],
                torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
                trust_remote_code=config["trust_remote_code"]
            )
            
            # Test generation
            inputs = tokenizer(self.test_text, return_tensors="pt")
            with torch.no_grad():
                outputs = model.generate(
                    **inputs,
                    max_new_tokens=config["max_new_tokens"],
                    temperature=config["temperature"],
                    do_sample=True,
                    pad_token_id=tokenizer.eos_token_id
                )
            
            response = tokenizer.decode(outputs[0], skip_special_tokens=True)
            logger.info(f"✅ LLM test successful! Response: {response[:100]}...")
            return True
            
        except Exception as e:
            logger.error(f"❌ HuggingFace LLM test failed: {e}")
            return False
    
    def _test_huggingface_embedding(self, config: Dict[str, Any]) -> bool:
        """Test HuggingFace embedding model."""
        try:
            from sentence_transformers import SentenceTransformer
            
            logger.info("Loading HuggingFace embedding model...")
            model = SentenceTransformer(config["model_path"])
            
            # Test embedding
            embedding = model.encode(self.test_text)
            logger.info(f"✅ Embedding test successful! Dimension: {embedding.shape}")
            return True
            
        except Exception as e:
            logger.error(f"❌ HuggingFace embedding test failed: {e}")
            return False
    
    def _test_gguf_llm(self, config: Dict[str, Any]) -> bool:
        """Test GGUF LLM model."""
        try:
            from llama_cpp import Llama
            
            logger.info("Loading GGUF LLM model...")
            model = Llama(
                model_path=config["model_path"],
                n_ctx=config["context_window"],
                verbose=False
            )
            
            # Test generation
            response = model(self.test_text, max_tokens=config["max_new_tokens"])
            logger.info(f"✅ GGUF LLM test successful! Response: {response['choices'][0]['text'][:100]}...")
            return True
            
        except Exception as e:
            logger.error(f"❌ GGUF LLM test failed: {e}")
            return False


def generate_smartydoc_config(model_path: str, model_type: str = "llm") -> str:
    """Generate SmartyDoc configuration for a given model."""
    
    detected_type = UniversalModelDetector.detect_model_type(model_path)
    config = UniversalModelDetector.get_model_config(detected_type, model_path)
    
    if model_type == "llm":
        return f"""
# Generated SmartyDoc LLM Configuration
llm:
  mode: universal
  max_new_tokens: {config.get('max_new_tokens', 256)}
  context_window: {config.get('context_window', 2048)}
  temperature: {config.get('temperature', 0.7)}

universal:
  model_path: "{model_path}"
  model_type: {detected_type}
  device: auto
  trust_remote_code: true
"""
    else:  # embedding
        return f"""
# Generated SmartyDoc Embedding Configuration
embedding:
  mode: universal
  ingest_mode: simple
  embed_dim: {config.get('embed_dim', 384)}

universal_embedding:
  model_path: "{model_path}"
  model_type: {detected_type}
  device: auto
  trust_remote_code: true
  normalize_embeddings: {config.get('normalize_embeddings', True)}
  max_length: {config.get('max_length', 512)}
"""


def main():
    parser = argparse.ArgumentParser(description="Universal Model Loader for SmartyDoc")
    parser.add_argument("--model-type", choices=["llm", "embedding"], required=True,
                       help="Type of model to test")
    parser.add_argument("--model-path", required=True,
                       help="Path to model or HuggingFace model name")
    parser.add_argument("--test", action="store_true",
                       help="Test the model loading")
    parser.add_argument("--generate-config", action="store_true",
                       help="Generate SmartyDoc configuration")
    
    args = parser.parse_args()
    
    tester = ModelTester()
    
    if args.test:
        if args.model_type == "llm":
            success = tester.test_llm_model(args.model_path)
        else:
            success = tester.test_embedding_model(args.model_path)
        
        if success:
            logger.info("🎉 Model test completed successfully!")
            sys.exit(0)
        else:
            logger.error("❌ Model test failed!")
            sys.exit(1)
    
    if args.generate_config:
        config = generate_smartydoc_config(args.model_path, args.model_type)
        print(config)
    
    # If no specific action, just detect and show info
    detected_type = UniversalModelDetector.detect_model_type(args.model_path)
    config = UniversalModelDetector.get_model_config(detected_type, args.model_path)
    
    print(f"Model Path: {args.model_path}")
    print(f"Detected Type: {detected_type}")
    print(f"Configuration: {config}")


if __name__ == "__main__":
    main()



