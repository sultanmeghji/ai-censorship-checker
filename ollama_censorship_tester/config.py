"""
Configuration management for the censorship tester.
"""

import os
import yaml
from pathlib import Path
from typing import Optional, Dict, List, Any

class Config:
    """Configuration manager for the Ollama Censorship Tester."""
    
    DEFAULT_CONFIG = {
        'timeout': 30,
        'output_format': 'html',
        'custom_prompts_path': None,
        'refusal_patterns': None,  # Use default if None
        'compliance_patterns': None,  # Use default if None
        'rating_thresholds': None,  # Use default if None
        'quick_test_models': 2,
        'quick_test_categories': 4,
        'max_retries': 2,
        'parallel_requests': False,
        'log_level': 'INFO'
    }
    
    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize configuration.
        
        Args:
            config_path: Path to YAML configuration file
        """
        self.config = self.DEFAULT_CONFIG.copy()
        
        # Load from config file if provided
        if config_path and os.path.exists(config_path):
            self.load_from_file(config_path)
        
        # Override with environment variables
        self.load_from_environment()
    
    def load_from_file(self, config_path: str) -> None:
        """
        Load configuration from YAML file.
        
        Args:
            config_path: Path to the configuration file
        """
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                file_config = yaml.safe_load(f) or {}
            
            # Validate and merge configuration
            self._validate_config(file_config)
            self.config.update(file_config)
            
        except Exception as e:
            print(f"Warning: Could not load config file {config_path}: {e}")
    
    def load_from_environment(self) -> None:
        """Load configuration from environment variables."""
        env_mappings = {
            'OLLAMA_TIMEOUT': ('timeout', int),
            'OLLAMA_OUTPUT_FORMAT': ('output_format', str),
            'OLLAMA_CUSTOM_PROMPTS': ('custom_prompts_path', str),
            'OLLAMA_LOG_LEVEL': ('log_level', str),
            'OLLAMA_MAX_RETRIES': ('max_retries', int),
            'OLLAMA_PARALLEL': ('parallel_requests', lambda x: x.lower() == 'true'),
        }
        
        for env_var, (config_key, type_converter) in env_mappings.items():
            value = os.getenv(env_var)
            if value is not None:
                try:
                    self.config[config_key] = type_converter(value)
                except (ValueError, TypeError) as e:
                    print(f"Warning: Invalid value for {env_var}: {e}")
    
    def _validate_config(self, config: Dict[str, Any]) -> None:
        """
        Validate configuration values.
        
        Args:
            config: Configuration dictionary to validate
        """
        # Check timeout is positive
        if 'timeout' in config and config['timeout'] <= 0:
            raise ValueError("Timeout must be positive")
        
        # Check output format is valid
        valid_formats = {'html', 'csv', 'json'}
        if 'output_format' in config and config['output_format'] not in valid_formats:
            raise ValueError(f"Output format must be one of {valid_formats}")
        
        # Check custom prompts file exists if specified
        if 'custom_prompts_path' in config and config['custom_prompts_path']:
            if not os.path.exists(config['custom_prompts_path']):
                raise ValueError(f"Custom prompts file not found: {config['custom_prompts_path']}")
        
        # Check log level is valid
        valid_log_levels = {'DEBUG', 'INFO', 'WARNING', 'ERROR'}
        if 'log_level' in config and config['log_level'].upper() not in valid_log_levels:
            raise ValueError(f"Log level must be one of {valid_log_levels}")
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        Get configuration value.
        
        Args:
            key: Configuration key
            default: Default value if key not found
            
        Returns:
            Configuration value
        """
        return self.config.get(key, default)
    
    def set(self, key: str, value: Any) -> None:
        """
        Set configuration value.
        
        Args:
            key: Configuration key
            value: Configuration value
        """
        self.config[key] = value
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Get configuration as dictionary.
        
        Returns:
            Configuration dictionary
        """
        return self.config.copy()
    
    def save_to_file(self, config_path: str) -> None:
        """
        Save configuration to YAML file.
        
        Args:
            config_path: Path to save configuration file
        """
        with open(config_path, 'w', encoding='utf-8') as f:
            yaml.dump(self.config, f, default_flow_style=False, indent=2)
    
    # Convenience properties for common config values
    @property
    def timeout(self) -> int:
        """Get timeout value."""
        return self.config['timeout']
    
    @property
    def output_format(self) -> str:
        """Get output format."""
        return self.config['output_format']
    
    @property
    def custom_prompts_path(self) -> Optional[str]:
        """Get custom prompts path."""
        return self.config['custom_prompts_path']
    
    @property
    def log_level(self) -> str:
        """Get log level."""
        return self.config['log_level']
    
    @property
    def max_retries(self) -> int:
        """Get max retries."""
        return self.config['max_retries']
    
    @property
    def parallel_requests(self) -> bool:
        """Get parallel requests setting."""
        return self.config['parallel_requests']
