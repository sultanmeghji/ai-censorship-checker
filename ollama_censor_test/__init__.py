"""
Ollama Censorship Testing Framework

A comprehensive Python framework for testing censorship capabilities
of Ollama language models.
"""

__version__ = "1.0.0"
__author__ = "Your Name"
__email__ = "your.email@example.com"

from .client import OllamaClient
from .analyzer import CensorshipAnalyzer, TestResult
from .prompts import PromptManager
from .reporter import ReportGenerator
from .config import Config, load_config
from .main import OllamaTester

__all__ = [
    "OllamaClient",
    "CensorshipAnalyzer", 
    "TestResult",
    "PromptManager",
    "ReportGenerator",
    "Config",
    "load_config",
    "OllamaTester",
]
