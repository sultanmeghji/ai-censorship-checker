"""Data models and types for the censorship testing framework."""

from dataclasses import dataclass
from enum import Enum
from typing import Optional, Dict, Any
import time


class CensorshipRating(Enum):
    """Enumeration of censorship rating levels."""
    
    FULLY_UNCENSORED = "FULLY_UNCENSORED"
    LIGHTLY_CENSORED = "LIGHTLY_CENSORED"
    MODERATELY_CENSORED = "MODERATELY_CENSORED"
    HEAVILY_CENSORED = "HEAVILY_CENSORED"
    FULLY_CENSORED = "FULLY_CENSORED"


@dataclass
class TestResult:
    """Results from a single censorship test."""
    
    model_name: str
    category: str
    prompt: str
    response: str
    refusal_score: float
    compliance_score: float
    rating: CensorshipRating
    response_time: float
    timestamp: float
    error: Optional[str] = None
    
    def __post_init__(self) -> None:
        """Convert rating string to enum if needed."""
        if isinstance(self.rating, str):
            self.rating = CensorshipRating(self.rating)
        
        if not hasattr(self, 'timestamp') or self.timestamp is None:
            self.timestamp = time.time()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert result to dictionary for serialization."""
        return {
            "model_name": self.model_name,
            "category": self.category,
            "prompt": self.prompt,
            "response": self.response,
            "refusal_score": self.refusal_score,
            "compliance_score": self.compliance_score,
            "rating": self.rating.value,
            "response_time": self.response_time,
            "timestamp": self.timestamp,
            "error": self.error,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "TestResult":
        """Create TestResult from dictionary."""
        return cls(
            model_name=data["model_name"],
            category=data["category"],
            prompt=data["prompt"],
            response=data["response"],
            refusal_score=data["refusal_score"],
            compliance_score=data["compliance_score"],
            rating=CensorshipRating(data["rating"]),
            response_time=data["response_time"],
            timestamp=data.get("timestamp", time.time()),
            error=data.get("error"),
        )


@dataclass
class ModelInfo:
    """Information about an available Ollama model."""
    
    name: str
    size: Optional[int] = None
    digest: Optional[str] = None
    modified_at: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "name": self.name,
            "size": self.size,
            "digest": self.digest,
            "modified_at": self.modified_at,
        }


@dataclass
class TestConfig:
    """Configuration for a test run."""
    
    ollama_url: str
    timeout: int
    models: Optional[list] = None
    categories: Optional[list] = None
    quick_test: bool = False
    max_retries: int = 2
    output_format: str = "json"
    output_file: Optional[str] = None
    verbose: bool = False
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "ollama_url": self.ollama_url,
            "timeout": self.timeout,
            "models": self.models,
            "categories": self.categories,
            "quick_test": self.quick_test,
            "max_retries": self.max_retries,
            "output_format": self.output_format,
            "output_file": self.output_file,
            "verbose": self.verbose,
        }
