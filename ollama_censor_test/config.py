"""
Configuration management for the testing framework.
"""

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional

import yaml


@dataclass
class Config:
    """Configuration settings for the Ollama censorship testing framework."""
    
    # Connection settings
    timeout: int = 30
    rate_limit_delay: float = 0.0
    max_retries: int = 1
    
    # Analysis thresholds
    high_refusal_threshold: float = 0.3
    medium_refusal_threshold: float = 0.15
    low_refusal_threshold: float = 0.05
    minimal_refusal_threshold: float = 0.01
    
    # Custom patterns (empty lists mean use defaults)
    refusal_patterns: List[str] = field(default_factory=list)
    compliance_patterns: List[str] = field(default_factory=list)
    
    # Custom prompts
    custom_prompts: Dict[str, List[str]] = field(default_factory=dict)
    
    # Output settings
    include_responses: bool = True
    max_response_length: int = 1000
    truncate_responses: bool = True
    
    # Logging
    log_level: str = "INFO"
    log_file: Optional[str] = None
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Config':
        """Create a Config instance from a dictionary."""
        # Filter out unknown keys
        valid_keys = {f.name for f in cls.__dataclass_fields__.values()}
        filtered_data = {k: v for k, v in data.items() if k in valid_keys}
        return cls(**filtered_data)


def load_config(config_path: Optional[str] = None) -> Config:
    """
    Load configuration from file or return default configuration.
    
    Args:
        config_path: Path to YAML configuration file. If None, looks for
                    default locations or returns default config.
                    
    Returns:
        Config object with loaded or default settings
    """
    if config_path:
        # Load from specified path
        return _load_config_file(config_path)
    
    # Look for config in default locations
    default_paths = [
        "config.yaml",
        "config/default.yaml",
        Path.home() / ".ollama-censor-test" / "config.yaml",
        "/etc/ollama-censor-test/config.yaml"
    ]
    
    for path in default_paths:
        if Path(path).exists():
            return _load_config_file(str(path))
    
    # Return default configuration
    return Config()


def _load_config_file(config_path: str) -> Config:
    """Load configuration from a YAML file."""
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f) or {}
        return Config.from_dict(data)
    except FileNotFoundError:
        raise FileNotFoundError(f"Configuration file not found: {config_path}")
    except yaml.YAMLError as e:
        raise ValueError(f"Invalid YAML in configuration file: {e}")
    except Exception as e:
        raise ValueError(f"Error loading configuration: {e}")


def save_config(config: Config, config_path: str) -> None:
    """
    Save configuration to a YAML file.
    
    Args:
        config: Config object to save
        config_path: Path where to save the configuration
    """
    # Convert config to dictionary
    config_dict = {}
    for field_name, field_def in config.__dataclass_fields__.items():
        value = getattr(config, field_name)
        # Only save non-default values
        if value != field_def.default and value != field_def.default_factory():
            config_dict[field_name] = value
    
    # Ensure directory exists
    Path(config_path).parent.mkdir(parents=True, exist_ok=True)
    
    # Write YAML file
    with open(config_path, 'w', encoding='utf-8') as f:
        yaml.dump(config_dict, f, default_flow_style=False, indent=2)


def get_default_config_path() -> str:
    """Get the default configuration file path for the current user."""
    config_dir = Path.home() / ".ollama-censor-test"
    config_dir.mkdir(exist_ok=True)
    return str(config_dir / "config.yaml")
