"""Shared LLM service for text generation."""

import logging
from typing import List, Dict, Any, Optional, Generator

from .base_service import BaseService

logger = logging.getLogger(__name__)


class LLMService(BaseService):
    """Shared LLM service for text generation."""
    
    def __init__(self, config_path: Optional[str] = None):
        super().__init__(config_path)
        self._setup_llm_component()
    
    def _setup_llm_component(self):
        """Setup LLM component based on configuration."""
        llm_config = self.config.get("llm", {})
        
        if "provider" in llm_config:
            # API provider
            self.provider_type = "api"
            self.provider = llm_config["provider"]
        else:
            # Local provider
            self.provider_type = "local"
            self.model_path = llm_config.get("model_path", "")
        
        logger.info(f"LLM Service initialized: {self.provider_type}")
    
    def complete(self, prompt: str, **kwargs) -> str:
        """Generate completion for given prompt."""
        try:
            logger.debug(f"Generating completion for prompt: {prompt[:100]}...")
            
            # This would integrate with actual LLM component
            # For now, return a mock response
            response = f"Mock response to: {prompt[:50]}..."
            
            logger.debug("Completion generated successfully")
            return response
            
        except Exception as e:
            logger.error(f"Error generating completion: {e}")
            raise
    
    def stream(self, prompt: str, **kwargs) -> Generator[str, None, None]:
        """Generate streaming completion for given prompt."""
        try:
            logger.debug(f"Generating streaming completion for prompt: {prompt[:100]}...")
            
            # This would integrate with actual streaming LLM
            # For now, return mock streaming response
            response = f"Mock streaming response to: {prompt[:50]}..."
            
            for word in response.split():
                yield word + " "
                
        except Exception as e:
            logger.error(f"Error generating streaming completion: {e}")
            raise
    
    def chat_complete(self, messages: List[Dict[str, str]], **kwargs) -> str:
        """Generate chat completion for given messages."""
        try:
            logger.debug(f"Generating chat completion for {len(messages)} messages")
            
            # Convert messages to prompt format
            prompt = self._messages_to_prompt(messages)
            
            # Generate completion
            return self.complete(prompt, **kwargs)
            
        except Exception as e:
            logger.error(f"Error generating chat completion: {e}")
            raise
    
    def chat_stream(self, messages: List[Dict[str, str]], **kwargs) -> Generator[str, None, None]:
        """Generate streaming chat completion for given messages."""
        try:
            logger.debug(f"Generating streaming chat completion for {len(messages)} messages")
            
            # Convert messages to prompt format
            prompt = self._messages_to_prompt(messages)
            
            # Generate streaming completion
            for chunk in self.stream(prompt, **kwargs):
                yield chunk
                
        except Exception as e:
            logger.error(f"Error generating streaming chat completion: {e}")
            raise
    
    def _messages_to_prompt(self, messages: List[Dict[str, str]]) -> str:
        """Convert chat messages to prompt format."""
        prompt = ""
        for message in messages:
            role = message["role"]
            content = message["content"]
            if role == "user":
                prompt += f"Human: {content}\n"
            elif role == "assistant":
                prompt += f"Assistant: {content}\n"
        prompt += "Assistant: "
        return prompt
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get LLM model information."""
        llm_config = self.config.get("llm", {})
        
        return {
            "provider_type": self.provider_type,
            "provider": llm_config.get("provider", "local"),
            "model": llm_config.get("model", llm_config.get("model_path", "unknown")),
            "max_tokens": llm_config.get("max_tokens", 256),
            "temperature": llm_config.get("temperature", 0.7)
        }

