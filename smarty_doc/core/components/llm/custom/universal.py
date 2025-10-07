# mypy: ignore-errors
from __future__ import annotations

import logging
import os
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

import torch
from llama_index.core.base.llms.generic_utils import (
    completion_response_to_chat_response,
    stream_completion_response_to_chat_response,
)
from llama_index.core.bridge.pydantic import Field, PrivateAttr
from llama_index.core.llms import (
    CompletionResponse,
    CustomLLM,
    LLMMetadata,
)
from llama_index.core.llms.callbacks import (
    llm_chat_callback,
    llm_completion_callback,
)

logger = logging.getLogger(__name__)


class UniversalModelLoader(CustomLLM):
    """Universal model loader that can handle any model format locally.
    
    Supports:
    - GGUF models (via llama-cpp-python)
    - PyTorch models (.bin, .safetensors)
    - ONNX models (.onnx)
    - HuggingFace models (auto-detected)
    - Custom model formats
    """

    model_path: str = Field(description="Path to model directory or file")
    model_type: Optional[str] = Field(default=None, description="Force specific model type")
    device: str = Field(default="auto", description="Device to run on (auto, cpu, cuda)")
    trust_remote_code: bool = Field(default=True, description="Trust remote code for HuggingFace models")
    prompt_style: Optional[str] = Field(default=None, description="Prompt style (auto-detected if None)")
    # Quantization settings
    load_in_8bit: bool = Field(default=False, description="Load model in 8-bit quantization")
    load_in_4bit: bool = Field(default=False, description="Load model in 4-bit quantization")
    
    # LLM-specific attributes
    max_new_tokens: int = Field(default=256, description="Maximum number of new tokens to generate")
    context_window: int = Field(default=2048, description="Maximum context window size")
    temperature: float = Field(default=0.7, description="Sampling temperature")
    
    # Additional generation parameters for better compatibility
    top_p: float = Field(default=0.9, description="Nucleus sampling parameter")
    top_k: int = Field(default=50, description="Top-k sampling parameter")
    repetition_penalty: float = Field(default=1.1, description="Repetition penalty")
    no_repeat_ngram_size: int = Field(default=2, description="No repeat n-gram size")
    
    # Private attributes for internal use
    _model: Optional[Any] = PrivateAttr(default=None)
    _tokenizer: Optional[Any] = PrivateAttr(default=None)
    _model_type_detected: Optional[str] = PrivateAttr(default=None)
    
    def __init__(
        self,
        model_path: str,
        model_type: Optional[str] = None,
        device: str = "auto",
        trust_remote_code: bool = True,
        prompt_style: Optional[str] = None,
        **kwargs
    ):
        # Pass all parameters including model_path to the parent constructor
        super().__init__(
            model_path=model_path,
            model_type=model_type,
            device=device,
            trust_remote_code=trust_remote_code,
            prompt_style=prompt_style,
            **kwargs
        )
        
        # Initialize model and tokenizer
        self._model = None
        self._tokenizer = None
        self._model_type_detected = None
        
        # Auto-detect prompt style if not specified
        self._detect_prompt_style()
        
        self._load_model()
    
    def _detect_prompt_style(self):
        """Auto-detect the appropriate prompt style based on model type."""
        if self.prompt_style is None:
            if "dialogpt" in self.model_path.lower():
                self.prompt_style = "dialogpt"
            elif "llama" in self.model_path.lower():
                self.prompt_style = "llama2"
            elif "mistral" in self.model_path.lower():
                self.prompt_style = "mistral"
            elif "gpt" in self.model_path.lower():
                self.prompt_style = "default"
            else:
                # Default to simple format for unknown models
                self.prompt_style = "default"
    
    def _detect_model_type(self) -> str:
        """Auto-detect model type based on files in directory."""
        model_path = Path(self.model_path)
        
        if not model_path.exists():
            raise ValueError(f"Model path does not exist: {model_path}")
        
        # Check for GGUF files
        gguf_files = list(model_path.glob("*.gguf"))
        if gguf_files:
            return "gguf"
        
        # Check for ONNX files
        onnx_files = list(model_path.glob("*.onnx"))
        if onnx_files:
            return "onnx"
        
        # Check for PyTorch files
        pytorch_files = list(model_path.glob("*.bin")) + list(model_path.glob("*.safetensors"))
        if pytorch_files:
            return "pytorch"
        
        # Check for HuggingFace format (config.json)
        if (model_path / "config.json").exists():
            return "huggingface"
        
        # Check for single file models
        if model_path.is_file():
            if model_path.suffix == ".gguf":
                return "gguf"
            elif model_path.suffix == ".onnx":
                return "onnx"
            elif model_path.suffix in [".bin", ".safetensors"]:
                return "pytorch"
        
        raise ValueError(f"Could not detect model type in: {model_path}")
    
    def _load_model(self):
        """Load model based on detected or specified type."""
        if self.model_type is None:
            self._model_type_detected = self._detect_model_type()
        else:
            self._model_type_detected = self.model_type
        
        logger.info(f"Loading {self._model_type_detected} model from {self.model_path}")
        
        if self._model_type_detected == "gguf":
            self._load_gguf_model()
        elif self._model_type_detected == "pytorch":
            self._load_pytorch_model()
        elif self._model_type_detected == "huggingface":
            self._load_huggingface_model()
        elif self._model_type_detected == "onnx":
            self._load_onnx_model()
        else:
            raise ValueError(f"Unsupported model type: {self._model_type_detected}")
    
    def _load_gguf_model(self):
        """Load GGUF model using llama-cpp-python."""
        try:
            from llama_cpp import Llama
        except ImportError:
            raise ImportError(
                "llama-cpp-python not found. Install with: pip install llama-cpp-python"
            )
        
        model_path = Path(self.model_path)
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
            verbose=False
        )
        
        # For GGUF, we'll use the model's built-in tokenizer
        self._tokenizer = None
    
    def _load_pytorch_model(self):
        """Load PyTorch model using transformers."""
        try:
            from transformers import AutoModelForCausalLM, AutoTokenizer
        except ImportError:
            raise ImportError(
                "transformers not found. Install with: pip install transformers torch"
            )
        
        # Determine device
        if self.device == "auto":
            device = "cuda" if torch.cuda.is_available() else "cpu"
        else:
            device = self.device
        
        logger.info(f"Loading tokenizer from {self.model_path}")
        
        # Load tokenizer with better error handling
        try:
            self._tokenizer = AutoTokenizer.from_pretrained(
                self.model_path,
                trust_remote_code=self.trust_remote_code,
                use_fast=True
            )
        except Exception as e:
            logger.warning(f"Failed to load tokenizer with fast=True, trying without: {e}")
            self._tokenizer = AutoTokenizer.from_pretrained(
                self.model_path,
                trust_remote_code=self.trust_remote_code,
                use_fast=False
            )
        
        # Ensure tokenizer has required tokens
        if self._tokenizer.pad_token is None:
            self._tokenizer.pad_token = self._tokenizer.eos_token
            logger.info(f"Set pad_token to eos_token: {self._tokenizer.eos_token}")
        
        logger.info(f"Loading model from {self.model_path}")
        
        # Intelligent GPU/CPU fallback loading
        if device == "cuda" and torch.cuda.is_available():
            success = self._try_load_on_gpu()
            if success:
                return
            else:
                logger.info("GPU loading failed, falling back to CPU")
                device = "cpu"
        
        # Load on CPU
        self._load_on_cpu()
        
        logger.info(f"Model loaded successfully on device: {device}")
        logger.info(f"Model type: {type(self._model)}")
        logger.info(f"Tokenizer type: {type(self._tokenizer)}")
    
    def _try_load_on_gpu(self):
        """Try to load model on GPU with various configurations."""
        from transformers import AutoModelForCausalLM
        
        logger.info("Attempting to load model on GPU...")
        
        # Configuration attempts in order of preference
        configs = [
            # 1. Try with 8-bit quantization
            {
                "name": "8-bit quantization",
                "kwargs": self._get_8bit_config(),
            },
            # 2. Try with 4-bit quantization  
            {
                "name": "4-bit quantization",
                "kwargs": self._get_4bit_config(),
            },
            # 3. Try without quantization
            {
                "name": "no quantization",
                "kwargs": self._get_gpu_config(),
            }
        ]
        
        for config in configs:
            try:
                logger.info(f"Trying {config['name']}...")
                self._model = AutoModelForCausalLM.from_pretrained(
                    self.model_path,
                    **config["kwargs"]
                )
                logger.info(f"Successfully loaded model with {config['name']} on GPU")
                return True
            except torch.cuda.OutOfMemoryError as e:
                logger.warning(f"GPU OOM with {config['name']}: {e}")
                # Clear GPU cache
                if torch.cuda.is_available():
                    torch.cuda.empty_cache()
                continue
            except Exception as e:
                logger.warning(f"Failed to load with {config['name']}: {e}")
                continue
        
        logger.warning("All GPU loading attempts failed, falling back to CPU")
        return False
    
    def _load_on_cpu(self):
        """Load model on CPU."""
        from transformers import AutoModelForCausalLM
        import os
        
        logger.info("Loading model on CPU...")
        
        # Force CPU-only mode by disabling CUDA
        original_cuda_visible = os.environ.get('CUDA_VISIBLE_DEVICES')
        os.environ['CUDA_VISIBLE_DEVICES'] = ''
        
        try:
            self._model = AutoModelForCausalLM.from_pretrained(
                self.model_path,
                torch_dtype=torch.float32,
                trust_remote_code=self.trust_remote_code,
                device_map=None,  # Explicitly disable device_map for CPU
                low_cpu_mem_usage=True,  # Use less CPU memory
                use_safetensors=True  # Use safetensors if available
            )
            logger.info("Successfully loaded model on CPU")
        except Exception as e:
            logger.error(f"Failed to load model on CPU: {e}")
            raise
        finally:
            # Restore original CUDA settings
            if original_cuda_visible is not None:
                os.environ['CUDA_VISIBLE_DEVICES'] = original_cuda_visible
            else:
                os.environ.pop('CUDA_VISIBLE_DEVICES', None)
    
    def _get_8bit_config(self):
        """Get 8-bit quantization configuration."""
        config = {
            "trust_remote_code": self.trust_remote_code,
            "torch_dtype": torch.float16,
            "device_map": "auto",
            "low_cpu_mem_usage": True
        }
        
        if self.load_in_8bit:
            try:
                from transformers import BitsAndBytesConfig
                config["quantization_config"] = BitsAndBytesConfig(
                    load_in_8bit=True,
                    llm_int8_threshold=6.0,
                    llm_int8_has_fp16_weight=False
                )
            except ImportError:
                logger.warning("BitsAndBytesConfig not available for 8-bit quantization")
        
        return config
    
    def _get_4bit_config(self):
        """Get 4-bit quantization configuration."""
        config = {
            "trust_remote_code": self.trust_remote_code,
            "torch_dtype": torch.float16,
            "device_map": "auto",
            "low_cpu_mem_usage": True
        }
        
        if self.load_in_4bit:
            try:
                from transformers import BitsAndBytesConfig
                config["quantization_config"] = BitsAndBytesConfig(
                    load_in_4bit=True,
                    bnb_4bit_compute_dtype=torch.float16,
                    bnb_4bit_use_double_quant=True,
                    bnb_4bit_quant_type="nf4"
                )
            except ImportError:
                logger.warning("BitsAndBytesConfig not available for 4-bit quantization")
        
        return config
    
    def _get_gpu_config(self):
        """Get basic GPU configuration without quantization."""
        return {
            "trust_remote_code": self.trust_remote_code,
            "torch_dtype": torch.float16,
            "device_map": "auto",
            "low_cpu_mem_usage": True
        }
    
    def _load_huggingface_model(self):
        """Load HuggingFace model."""
        self._load_pytorch_model()  # HuggingFace models are PyTorch models
    
    def _load_onnx_model(self):
        """Load ONNX model."""
        try:
            import onnxruntime as ort
        except ImportError:
            raise ImportError(
                "onnxruntime not found. Install with: pip install onnxruntime"
            )
        
        model_path = Path(self.model_path)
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
                self._tokenizer = AutoTokenizer.from_pretrained("microsoft/DialoGPT-medium")
        except ImportError:
            raise ImportError("transformers required for ONNX tokenizer")
    
    @property
    def metadata(self) -> LLMMetadata:
        """Get model metadata."""
        return LLMMetadata(
            context_window=self.context_window,
            num_output=self.max_new_tokens,
            model_name=f"universal_{self._model_type_detected}",
        )
    
    @llm_completion_callback()
    def complete(self, prompt: str, **kwargs) -> CompletionResponse:
        """Complete the prompt using the loaded model."""
        # Format prompt according to the detected style
        formatted_prompt = self._format_prompt(prompt)
        
        logger.debug(f"Original prompt: {prompt}")
        logger.debug(f"Formatted prompt: {formatted_prompt}")
        logger.debug(f"Model type: {self._model_type_detected}")
        
        if self._model_type_detected == "gguf":
            return self._complete_gguf(formatted_prompt, **kwargs)
        elif self._model_type_detected in ["pytorch", "huggingface"]:
            return self._complete_pytorch(formatted_prompt, **kwargs)
        elif self._model_type_detected == "onnx":
            return self._complete_onnx(formatted_prompt, **kwargs)
        else:
            raise ValueError(f"Completion not implemented for {self._model_type_detected}")
    
    def _format_prompt(self, prompt: str) -> str:
        """Format prompt according to the detected prompt style."""
        from smarty_doc.core.components.llm.prompt_helper import get_prompt_style
        
        try:
            prompt_style = get_prompt_style(self.prompt_style)
            return prompt_style.completion_to_prompt(prompt)
        except Exception as e:
            # Fallback to original prompt if formatting fails
            print(f"Warning: Prompt formatting failed: {e}")
            return prompt
    
    def _complete_gguf(self, prompt: str, **kwargs) -> CompletionResponse:
        """Complete using GGUF model."""
        response = self._model(
            prompt,
            max_tokens=self.max_new_tokens,
            temperature=self.temperature,
            stop=["</s>", "\n\n"],
            echo=False
        )
        
        return CompletionResponse(
            text=response["choices"][0]["text"],
            raw=response
        )
    
    def _complete_pytorch(self, prompt: str, **kwargs) -> CompletionResponse:
        """Complete using PyTorch model."""
        try:
            # Ensure we have proper tokenizer setup
            if self._tokenizer.pad_token is None:
                self._tokenizer.pad_token = self._tokenizer.eos_token
            
            logger.debug(f"Input prompt: '{prompt}'")
            logger.debug(f"Tokenizer pad_token: {self._tokenizer.pad_token}")
            logger.debug(f"Tokenizer eos_token: {self._tokenizer.eos_token}")
            
            # Tokenize input with proper parameters
            inputs = self._tokenizer(
                prompt, 
                return_tensors="pt", 
                padding=True, 
                truncation=True, 
                max_length=512,  # Reasonable limit for most models
                add_special_tokens=True
            )
            
            # Move inputs to the same device as the model
            device = next(self._model.parameters()).device
            inputs = {k: v.to(device) for k, v in inputs.items()}
            
            logger.debug(f"Input shape: {inputs['input_ids'].shape}")
            logger.debug(f"Device: {device}")
            
            # Prepare generation parameters that work for most models
            generation_kwargs = {
                "max_new_tokens": min(self.max_new_tokens, 150),  # Reasonable limit
                "do_sample": True,
                "pad_token_id": self._tokenizer.pad_token_id,
                "eos_token_id": self._tokenizer.eos_token_id,
                "return_dict_in_generate": True,
                "output_scores": False,
            }
            
            # Add temperature and sampling parameters only if supported
            try:
                generation_kwargs.update({
                    "temperature": max(self.temperature, 0.1),  # Ensure minimum temperature
                    "top_p": self.top_p,
                    "top_k": self.top_k,
                    "repetition_penalty": self.repetition_penalty,
                    "no_repeat_ngram_size": self.no_repeat_ngram_size,
                })
            except Exception as e:
                logger.warning(f"Some generation parameters not supported: {e}")
                # Fall back to basic parameters
                generation_kwargs.update({
                    "temperature": max(self.temperature, 0.1),
                    "do_sample": True,
                })
            
            logger.debug(f"Generation kwargs: {generation_kwargs}")
            
            with torch.no_grad():
                outputs = self._model.generate(**inputs, **generation_kwargs)
            
            logger.debug(f"Output type: {type(outputs)}")
            logger.debug(f"Output shape: {outputs.shape if hasattr(outputs, 'shape') else 'No shape'}")
            
            # Handle different output formats
            if hasattr(outputs, 'sequences'):
                # Newer transformers format
                generated_sequences = outputs.sequences
            else:
                # Older format
                generated_sequences = outputs
            
            # Decode only the new tokens (excluding the input prompt)
            input_length = inputs["input_ids"].shape[1]
            generated_tokens = generated_sequences[0][input_length:]
            
            # Decode the generated tokens
            response = self._tokenizer.decode(generated_tokens, skip_special_tokens=True)
            
            # Clean up the response
            response = self._clean_response(response)
            
            logger.debug(f"Generated response: '{response}'")
            
            return CompletionResponse(
                text=response,
                raw={"generated_text": response, "input_length": input_length, "output_length": len(generated_tokens)}
            )
            
        except Exception as e:
            logger.error(f"Error in PyTorch completion: {e}")
            # Return a fallback response
            return CompletionResponse(
                text="I'm sorry, I encountered an error generating a response.",
                raw={"error": str(e)}
            )
    
    def _clean_response(self, response: str) -> str:
        """Clean up the generated response."""
        if not response:
            return "I'm not sure how to respond to that."
        
        response = response.strip()
        
        # Remove any role prefixes that might leak through
        prefixes_to_remove = ["User:", "Bot:", "Assistant:", "Human:", "AI:"]
        for prefix in prefixes_to_remove:
            if response.startswith(prefix):
                response = response[len(prefix):].strip()
        
        # Remove any trailing incomplete sentences or fragments
        if response:
            # Find the last complete sentence
            sentence_endings = ['.', '!', '?', ':', ';']
            last_complete = -1
            for ending in sentence_endings:
                pos = response.rfind(ending)
                if pos > last_complete:
                    last_complete = pos
            
            # If we found a complete sentence, truncate there
            if last_complete > 0 and last_complete > len(response) * 0.5:
                response = response[:last_complete + 1]
        
        # Ensure we have a reasonable response
        if len(response.strip()) < 2:
            return "I understand you're trying to communicate with me."
        
        return response.strip()
    
    def _complete_onnx(self, prompt: str, **kwargs) -> CompletionResponse:
        """Complete using ONNX model."""
        # Tokenize input
        inputs = self._tokenizer(prompt, return_tensors="np")
        
        # Run inference
        outputs = self._model.run(
            None, 
            {name: inputs[name] for name in self._model.get_inputs()[0].name}
        )
        
        # Decode output (this is simplified - you might need more complex logic)
        response = self._tokenizer.decode(outputs[0][0], skip_special_tokens=True)
        
        return CompletionResponse(
            text=response,
            raw={"generated_text": response}
        )
    
    def stream_complete(self, prompt: str, **kwargs):
        """Stream completion - not implemented, falls back to regular completion."""
        # For now, just return the regular completion
        # In a real implementation, you'd want to stream the response
        completion = self.complete(prompt, **kwargs)
        yield completion
    
    @llm_chat_callback()
    def chat(self, messages: List[Any], **kwargs) -> Any:
        """Chat interface."""
        # Convert messages to prompt
        prompt = self._messages_to_prompt(messages)
        completion_response = self.complete(prompt, **kwargs)
        return completion_response_to_chat_response(completion_response)
    
    def _messages_to_prompt(self, messages: List[Any]) -> str:
        """Convert messages to prompt string."""
        from smarty_doc.core.components.llm.prompt_helper import get_prompt_style
        
        try:
            prompt_style = get_prompt_style(self.prompt_style)
            return prompt_style.messages_to_prompt(messages)
        except Exception as e:
            # Fallback to simple implementation
            logger.warning(f"Prompt formatting failed: {e}, using simple format")
            prompt = ""
            for message in messages:
                if hasattr(message, 'content'):
                    prompt += f"{message.content}\n"
                else:
                    prompt += f"{message}\n"
            return prompt.strip()
