# mypy: ignore-errors
from __future__ import annotations

import logging
import os
from pathlib import Path
from typing import Any, List, Optional, Union

import numpy as np
import torch
from llama_index.core.bridge.pydantic import Field, PrivateAttr
from llama_index.core.embeddings import BaseEmbedding

logger = logging.getLogger(__name__)


class UniversalEmbeddingLoader(BaseEmbedding):
    """Universal embedding loader that can handle any embedding model format locally.
    
    Supports:
    - HuggingFace models (.bin, .safetensors, config.json)
    - ONNX embedding models (.onnx)
    - Sentence Transformers models
    - Custom embedding models
    - GGUF embedding models (via llama-cpp-python)
    """

    model_path: str = Field(description="Path to embedding model directory or file")
    model_type: Optional[str] = Field(default=None, description="Force specific model type")
    device: str = Field(default="auto", description="Device to run on (auto, cpu, cuda)")
    trust_remote_code: bool = Field(default=True, description="Trust remote code for HuggingFace models")
    normalize_embeddings: bool = Field(default=True, description="Normalize embeddings")
    max_length: int = Field(default=512, description="Maximum sequence length")
    
    # Private attributes for internal use
    _model: Optional[Any] = PrivateAttr(default=None)
    _tokenizer: Optional[Any] = PrivateAttr(default=None)
    _model_type_detected: Optional[str] = PrivateAttr(default=None)
    _embed_dim: Optional[int] = PrivateAttr(default=None)
    
    def __init__(
        self,
        model_path: str,
        model_type: Optional[str] = None,
        device: str = "auto",
        trust_remote_code: bool = True,
        normalize_embeddings: bool = True,
        max_length: int = 512,
        **kwargs
    ):
        super().__init__(
            model_path=model_path,
            model_type=model_type,
            device=device,
            trust_remote_code=trust_remote_code,
            normalize_embeddings=normalize_embeddings,
            max_length=max_length,
            **kwargs
        )
        
        # Initialize model and tokenizer
        self._model = None
        self._tokenizer = None
        self._model_type_detected = None
        self._embed_dim = None
        
        self._load_model()
    
    def _detect_model_type(self) -> str:
        """Auto-detect embedding model type based on files in directory."""
        model_path = Path(self._model_path)
        
        if not model_path.exists():
            raise ValueError(f"Model path does not exist: {model_path}")
        
        # Check for GGUF files (embedding models)
        gguf_files = list(model_path.glob("*.gguf"))
        if gguf_files:
            return "gguf"
        
        # Check for ONNX files
        onnx_files = list(model_path.glob("*.onnx"))
        if onnx_files:
            return "onnx"
        
        # Check for Sentence Transformers format
        if (model_path / "sentence_bert_config.json").exists():
            return "sentence_transformers"
        
        # Check for HuggingFace format (config.json)
        if (model_path / "config.json").exists():
            return "huggingface"
        
        # Check for PyTorch files
        pytorch_files = list(model_path.glob("*.bin")) + list(model_path.glob("*.safetensors"))
        if pytorch_files:
            return "pytorch"
        
        # Check for single file models
        if model_path.is_file():
            if model_path.suffix == ".gguf":
                return "gguf"
            elif model_path.suffix == ".onnx":
                return "onnx"
            elif model_path.suffix in [".bin", ".safetensors"]:
                return "pytorch"
        
        raise ValueError(f"Could not detect embedding model type in: {model_path}")
    
    def _load_model(self):
        """Load embedding model based on detected or specified type."""
        if self.model_type is None:
            self._model_type_detected = self._detect_model_type()
        else:
            self._model_type_detected = self.model_type
        
        logger.info(f"Loading {self._model_type_detected} embedding model from {self.model_path}")
        
        if self._model_type_detected == "gguf":
            self._load_gguf_model()
        elif self._model_type_detected == "pytorch":
            self._load_pytorch_model()
        elif self._model_type_detected == "huggingface":
            self._load_huggingface_model()
        elif self._model_type_detected == "sentence_transformers":
            self._load_sentence_transformers_model()
        elif self._model_type_detected == "onnx":
            self._load_onnx_model()
        else:
            raise ValueError(f"Unsupported embedding model type: {self._model_type_detected}")
    
    def _load_gguf_model(self):
        """Load GGUF embedding model using llama-cpp-python."""
        try:
            from llama_cpp import Llama
        except ImportError:
            raise ImportError(
                "llama-cpp-python not found. Install with: pip install llama-cpp-python"
            )
        
        model_path = Path(self._model_path)
        if model_path.is_file():
            gguf_file = model_path
        else:
            gguf_files = list(model_path.glob("*.gguf"))
            if not gguf_files:
                raise ValueError(f"No GGUF files found in {model_path}")
            gguf_file = gguf_files[0]
        
        self._model = Llama(
            model_path=str(gguf_file),
            n_gpu_layers=-1 if self.device == "auto" else 0,
            verbose=False,
            embedding=True  # Enable embedding mode
        )
        
        # For GGUF, we'll use the model's built-in tokenizer
        self._tokenizer = None
        self._embed_dim = 768  # Default, will be updated after first inference
    
    def _load_pytorch_model(self):
        """Load PyTorch embedding model using transformers."""
        try:
            from transformers import AutoModel, AutoTokenizer
        except ImportError:
            raise ImportError(
                "transformers not found. Install with: pip install transformers torch"
            )
        
        # Determine device
        if self.device == "auto":
            device = "cuda" if torch.cuda.is_available() else "cpu"
        else:
            device = self.device
        
        # Load tokenizer
        self._tokenizer = AutoTokenizer.from_pretrained(
            self._model_path,
            trust_remote_code=self.trust_remote_code
        )
        
        # Load model
        self._model = AutoModel.from_pretrained(
            self._model_path,
            torch_dtype=torch.float16 if device == "cuda" else torch.float32,
            device_map="auto" if device == "cuda" else None,
            trust_remote_code=self.trust_remote_code
        )
        
        if device == "cpu":
            self._model = self._model.to(device)
        
        # Get embedding dimension
        self._embed_dim = self._model.config.hidden_size
    
    def _load_huggingface_model(self):
        """Load HuggingFace embedding model."""
        self._load_pytorch_model()  # HuggingFace models are PyTorch models
    
    def _load_sentence_transformers_model(self):
        """Load Sentence Transformers model."""
        try:
            from sentence_transformers import SentenceTransformer
        except ImportError:
            raise ImportError(
                "sentence-transformers not found. Install with: pip install sentence-transformers"
            )
        
        self._model = SentenceTransformer(self.model_path)
        self._tokenizer = None  # SentenceTransformers handles tokenization internally
        self._embed_dim = self._model.get_sentence_embedding_dimension()
    
    def _load_onnx_model(self):
        """Load ONNX embedding model."""
        try:
            import onnxruntime as ort
            
        except ImportError:
            raise ImportError(
                "onnxruntime not found. Install with: pip install onnxruntime"
            )
        
        model_path = Path(self._model_path)
        if model_path.is_file():
            onnx_file = model_path
        else:
            onnx_files = list(model_path.glob("*.onnx"))
            if not onnx_files:
                raise ValueError(f"No ONNX files found in {model_path}")
            onnx_file = onnx_files[0]
        
        # Configure ONNX Runtime
        providers = ["CUDAExecutionProvider", "CPUExecutionProvider"] if self.device != "cpu" else ["CPUExecutionProvider"]
        
        self._model = ort.InferenceSession(str(onnx_file), providers=providers)
        
        # For ONNX, we need a separate tokenizer
        try:
            from transformers import AutoTokenizer
            # Try to find tokenizer in the same directory or use a default one
            tokenizer_path = model_path / "tokenizer"
            if tokenizer_path.exists():
                self._tokenizer = AutoTokenizer.from_pretrained(str(tokenizer_path))
            else:
                # Use a default tokenizer - you might want to specify this
                self._tokenizer = AutoTokenizer.from_pretrained("sentence-transformers/all-MiniLM-L6-v2")
        except ImportError:
            raise ImportError("transformers required for ONNX tokenizer")
        
        # Get embedding dimension from model output shape
        output_shape = self._model.get_outputs()[0].shape
        self._embed_dim = output_shape[-1] if len(output_shape) > 1 else output_shape[0]
    
    def _get_text_embedding(self, text: str) -> List[float]:
        """Get embedding for a single text."""
        if self._model_type_detected == "gguf":
            return self._embed_gguf(text)
        elif self._model_type_detected in ["pytorch", "huggingface"]:
            return self._embed_pytorch(text)
        elif self._model_type_detected == "sentence_transformers":
            return self._embed_sentence_transformers(text)
        elif self._model_type_detected == "onnx":
            return self._embed_onnx(text)
        else:
            raise ValueError(f"Embedding not implemented for {self._model_type_detected}")
    
    def _embed_gguf(self, text: str) -> List[float]:
        """Embed using GGUF model."""
        # GGUF models with embedding support
        embedding = self._model.create_embedding(text)
        return embedding["data"]
    
    def _embed_pytorch(self, text: str) -> List[float]:
        """Embed using PyTorch model."""
        inputs = self._tokenizer(
            text,
            return_tensors="pt",
            truncation=True,
            max_length=self.max_length,
            padding=True
        )
        
        with torch.no_grad():
            outputs = self._model(**inputs)
            # Use mean pooling of last hidden states
            embeddings = outputs.last_hidden_state.mean(dim=1).squeeze()
            
            if self.normalize_embeddings:
                embeddings = torch.nn.functional.normalize(embeddings, p=2, dim=0)
            
            return embeddings.cpu().numpy().tolist()
    
    def _embed_sentence_transformers(self, text: str) -> List[float]:
        """Embed using Sentence Transformers model."""
        embedding = self._model.encode(text, normalize_embeddings=self.normalize_embeddings)
        return embedding.tolist()
    
    def _embed_onnx(self, text: str) -> List[float]:
        """Embed using ONNX model."""
        # Tokenize input
        inputs = self._tokenizer(
            text,
            return_tensors="np",
            truncation=True,
            max_length=self.max_length,
            padding=True
        )
        
        # Run inference
        outputs = self._model.run(None, inputs)
        
        # Extract embeddings (simplified - you might need more complex logic)
        embeddings = outputs[0][0]
        
        if self.normalize_embeddings:
            embeddings = embeddings / np.linalg.norm(embeddings)
        
        return embeddings.tolist()
    
    def _get_query_embedding(self, query: str) -> List[float]:
        """Get query embedding."""
        return self._get_text_embedding(query)
    
    async def _aget_query_embedding(self, query: str) -> List[float]:
        """Get query embedding asynchronously."""
        return self._get_query_embedding(query)
    
    def _get_text_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Get embeddings for multiple texts."""
        embeddings = []
        for text in texts:
            embeddings.append(self._get_text_embedding(text))
        return embeddings
    
    @property
    def embedding_dim(self) -> int:
        """Get embedding dimension."""
        return self._embed_dim or 768  # Default fallback
    
    def get_text_embedding(self, text: str) -> List[float]:
        """Get embedding for a single text."""
        return self._get_text_embedding(text)
    
    def get_text_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Get embeddings for multiple texts."""
        return self._get_text_embeddings(texts)
