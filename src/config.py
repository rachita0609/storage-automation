import os
import json
from typing import Dict, Any
from pathlib import Path


class Config:
    def __init__(self, config_path: str = "config.json"):
        self.config_path = config_path
        self.config = self._load_config()
    
    def _load_config(self) -> Dict[str, Any]:
        if os.path.exists(self.config_path):
            with open(self.config_path, 'r') as f:
                return json.load(f)
        return self._default_config()
    
    def _default_config(self) -> Dict[str, Any]:
        return {
            "data_directory": "data",
            "output_directory": "output",
            "collection_timeout": 30,
            "retry_attempts": 3,
            "retry_backoff": 2,
            "log_level": "INFO",
            "thresholds": {
                "warning": 80,
                "high": 85,
                "critical": 90
            }
        }
    
    def get(self, key: str, default: Any = None) -> Any:
        return self.config.get(key, default)
    
    @property
    def data_dir(self) -> Path:
        return Path(self.get("data_directory", "data"))
    
    @property
    def output_dir(self) -> Path:
        path = Path(self.get("output_directory", "output"))
        path.mkdir(exist_ok=True)
        return path
    
    @property
    def thresholds(self) -> Dict[str, float]:
        """Get utilization thresholds for status classification"""
        return self.get("thresholds", {
            "warning": 80,
            "high": 85,
            "critical": 90
        })


# Global config instance
_config_instance = None

def get_config() -> Config:
    """Get or create global config instance"""
    global _config_instance
    if _config_instance is None:
        _config_instance = Config()
    return _config_instance
