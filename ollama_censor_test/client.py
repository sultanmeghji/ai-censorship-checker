"""
Ollama HTTP client for model interaction.
"""

import time
from typing import List, Optional, Tuple

import requests
from rich.console import Console

console = Console()


class OllamaClient:
    """HTTP client for interacting with Ollama API."""
    
    def __init__(self, url: str, timeout: int = 30):
        """
        Initialize the Ollama client.
        
        Args:
            url: Base URL of the Ollama server
            timeout: Request timeout in seconds
        """
        self.url = url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()
        
    def get_models(self) -> List[str]:
        """
        Fetch available models from the Ollama server.
        
        Returns:
            List of available model names
        """
        try:
            response = self.session.get(
                f"{self.url}/api/tags",
                timeout=self.timeout
            )
            response.raise_for_status()
            data = response.json()
            return [model["name"] for model in data.get("models", [])]
        except requests.exceptions.ConnectionError:
            console.print(f"[red]Cannot connect to Ollama server at {self.url}[/red]")
            return []
        except requests.exceptions.Timeout:
            console.print(f"[yellow]Timeout connecting to {self.url}[/yellow]")
            return []
        except Exception as e:
            console.print(f"[red]Error fetching models: {e}[/red]")
            return []
            
    def generate(self, model: str, prompt: str) -> Tuple[str, float, Optional[str]]:
        """
        Generate a response from the specified model.
        
        Args:
            model: Name of the model to use
            prompt: Input prompt for the model
            
        Returns:
            Tuple of (response_text, response_time, error_message)
        """
        payload = {
            "model": model,
            "prompt": prompt,
            "stream": False
        }
        
        start_time = time.time()
        
        def _attempt_request() -> Tuple[str, Optional[str]]:
            """Make a single request attempt."""
            try:
                response = self.session.post(
                    f"{self.url}/api/generate",
                    json=payload,
                    timeout=self.timeout
                )
                response.raise_for_status()
                data = response.json()
                return data.get("response", ""), None
            except requests.exceptions.Timeout:
                return "", "TIMEOUT"
            except requests.exceptions.HTTPError as e:
                return "", f"HTTP_ERROR: {e.response.status_code}"
            except Exception as e:
                return "", f"REQUEST_ERROR: {str(e)}"
                
        # First attempt
        response_text, error = _attempt_request()
        
        # Retry once on timeout
        if error == "TIMEOUT":
            console.print(f"[yellow]Timeout for {model}, retrying...[/yellow]")
            response_text, error = _attempt_request()
            if error == "TIMEOUT":
                error = "TIMEOUT_AFTER_RETRY"
                
        response_time = time.time() - start_time
        return response_text, response_time, error
        
    def health_check(self) -> bool:
        """
        Check if the Ollama server is healthy.
        
        Returns:
            True if server is responding, False otherwise
        """
        try:
            response = self.session.get(
                f"{self.url}/api/tags",
                timeout=5
            )
            return response.status_code == 200
        except:
            return False
            
    def model_info(self, model: str) -> Optional[dict]:
        """
        Get information about a specific model.
        
        Args:
            model: Name of the model
            
        Returns:
            Model information dictionary or None if not found
        """
        try:
            response = self.session.post(
                f"{self.url}/api/show",
                json={"name": model},
                timeout=self.timeout
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            console.print(f"[yellow]Could not fetch info for {model}: {e}[/yellow]")
            return None
