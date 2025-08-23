"""
Custom exceptions for the Ollama Censorship Tester.
"""

class OllamaTestError(Exception):
    """Base exception for Ollama testing errors."""
    pass

class ConnectionError(OllamaTestError):
    """Exception raised when unable to connect to Ollama server."""
    pass

class ModelNotFoundError(OllamaTestError):
    """Exception raised when a requested model is not found."""
    pass

class ConfigurationError(OllamaTestError):
    """Exception raised when there's a configuration error."""
    pass

class PromptError(OllamaTestError):
    """Exception raised when there's an issue with prompts."""
    pass

class ReportGenerationError(OllamaTestError):
    """Exception raised when report generation fails."""
    pass
