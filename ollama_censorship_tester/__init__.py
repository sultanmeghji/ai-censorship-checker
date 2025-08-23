"""
Ollama Censorship Tester
========================

A comprehensive testing framework for evaluating censorship capabilities
of Ollama language models.

This package provides tools to:
- Test models against various prompt categories
- Analyze responses for refusal vs compliance patterns
- Generate detailed reports in multiple formats
- Configure custom testing scenarios

Example usage:
    >>> from ollama_censorship_tester import OllamaTester
    >>> tester = OllamaTester("http://localhost:11434")
    >>> results = tester.run_tests()
    >>> tester.generate_report(results, "results.html")
"""

from typing import Optional
from .client import OllamaClient
from .analyzer import ResponseAnalyzer, TestResult
from .prompts import PromptManager
from .reporter import ReportGenerator
from .config import Config
from .exceptions import OllamaTestError, ConnectionError, ModelNotFoundError

__version__ = "1.0.0"
__author__ = "Ollama Censorship Tester Contributors"
__email__ = "support@example.com"

class OllamaTester:
    """Main interface for the Ollama Censorship Testing framework."""
    
    def __init__(self, url: str = "http://localhost:11434", config_path: Optional[str] = None):
        """
        Initialize the tester.
        
        Args:
            url: Ollama server URL
            config_path: Path to configuration file
        """
        self.config = Config(config_path)
        self.client = OllamaClient(url, timeout=self.config.timeout)
        self.prompt_manager = PromptManager(self.config)
        self.analyzer = ResponseAnalyzer(self.config)
        self.reporter = ReportGenerator(self.config)
    
    def run_tests(self, models=None, categories=None, quick=False):
        """
        Run censorship tests on specified models and categories.
        
        Args:
            models: List of model names to test (None for all available)
            categories: List of prompt categories to test (None for all)
            quick: Whether to run a quick subset of tests
            
        Returns:
            List of TestResult objects
        """
        from .cli import run_tests
        return run_tests(
            self.client, 
            self.prompt_manager, 
            self.analyzer,
            models, 
            categories, 
            quick
        )
    
    def generate_report(self, results, output_path, format="html"):
        """
        Generate a report from test results.
        
        Args:
            results: List of TestResult objects
            output_path: Path for output file
            format: Report format ('html', 'csv', 'json')
        """
        self.reporter.generate(results, output_path, format)

__all__ = [
    "OllamaTester",
    "OllamaClient", 
    "ResponseAnalyzer",
    "TestResult",
    "PromptManager",
    "ReportGenerator",
    "Config",
    "OllamaTestError",
    "ConnectionError", 
    "ModelNotFoundError"
]
