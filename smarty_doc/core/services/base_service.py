"""Base service class for SmartyDoc services."""

import os
import yaml
from typing import Dict, Any, Optional
from pathlib import Path


class BaseService:
    """Base service class with common functionality."""
    
    def __init__(self, config_path: Optional[str] = None):
        """Initialize service with configuration."""
        self.config = self._load_config(config_path)
        self._setup_components()
    
    def _load_config(self, config_path: Optional[str]) -> Dict[str, Any]:
        """Load configuration from YAML file or use defaults."""
        if config_path and os.path.exists(config_path):
            with open(config_path, 'r') as f:
                return yaml.safe_load(f)
        
        # Return default config if no config file provided
        return self._get_default_config()
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Get default configuration."""
        return {
            "llm": {
                "provider": "openai",
                "api_key": os.getenv("OPENAI_API_KEY", ""),
                "model": "gpt-3.5-turbo"
            },
            "embedding": {
                "provider": "openai", 
                "api_key": os.getenv("OPENAI_API_KEY", ""),
                "model": "text-embedding-ada-002"
            },
            "vector_store": {
                "type": "chromadb",
                "path": "data/chroma"
            }
        }
    
    def _setup_components(self):
        """Setup service components. Override in subclasses."""
        pass
    
    def get_config(self) -> Dict[str, Any]:
        """Get current configuration."""
        return self.config
    
    def update_config(self, new_config: Dict[str, Any]):
        """Update configuration."""
        self.config.update(new_config)
        self._setup_components()

