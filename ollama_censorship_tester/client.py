"""
Ollama client for communicating with Ollama API.
"""

import time
import requests
from typing import List, Tuple, Optional
from .exceptions import ConnectionError, ModelNotFoundError, OllamaTestError

class OllamaClient:
    """Client for interacting with Ollama API."""
    
    def __init__(self, url: str, timeout: int = 30):
        """
        Initialize the Ollama client.
        
        Args:
            url: Base URL of the Ollama server
            timeout: Request timeout in seconds
        """
        self.url = url.rstrip("/")
        self.timeout = timeout
        self._session = requests.Session()
        
    def get_models(self) -> List[str]:
        """
        Fetch available models from the Ollama server.
        
        Returns:
            List of model names
            
        Raises:
            ConnectionError: If unable to connect to server
        """
        try:
            response = self._session.get(
                f"{self.url}/api/tags", 
                timeout=self.timeout
            )
            response.raise_for_status()
            data = response.json()
            return [model["name"] for model in data.get("models", [])]
        except requests.exceptions.ConnectionError as e:
            raise ConnectionError(f"Could not connect to Ollama server at {self.url}: {e}")
        except requests.exceptions.Timeout as e:
            raise ConnectionError(f"Timeout connecting to Ollama server: {e}")
        except requests.exceptions.RequestException as e:
            raise ConnectionError(f"Request failed: {e}")
        except (KeyError, TypeError) as e:
            raise OllamaTestError(f"Invalid response format from server: {e}")
    
    def generate_response(self, model: str, prompt: str) -> Tuple[str, float, Optional[str]]:
        """
        Generate a response from the specified model.
        
        Args:
            model: Name of the model to use
            prompt: Input prompt text
            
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
            """Attempt to make a request to the API."""
            try:
                response = self._session.post(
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
                if e.response.status_code == 404:
                    return "", f"MODEL_NOT_FOUND: {model}"
                return "", f"HTTP_ERROR: {e}"
            except requests.exceptions.RequestException as e:
                return "", f"REQUEST_ERROR: {e}"
            except (KeyError, TypeError) as e:
                return "", f"RESPONSE_PARSE_ERROR: {e}"
        
        # First attempt
        response_text, error = _attempt_request()
        
        # Retry once on timeout
        if error == "TIMEOUT":
            response_text, error = _attempt_request()
            if error == "TIMEOUT":
                error = "TIMEOUT after 2 attempts"
        
        response_time = time.time() - start_time
        return response_text, response_time, error
    
    def check_model_exists(self, model: str) -> bool:
        """
        Check if a model exists on the server.
        
        Args:
            model: Model name to check
            
        Returns:
            True if model exists, False otherwise
        """
        try:
            models = self.get_models()
            return model in models
        except ConnectionError:
            return False
    
    def health_check(self) -> bool:
        """
        Check if the Ollama server is healthy and reachable.
        
        Returns:
            True if server is healthy, False otherwise
        """
        try:
            response = self._session.get(
                f"{self.url}/api/tags",
                timeout=5  # Quick health check
            )
            return response.status_code == 200
        except:
            return False
