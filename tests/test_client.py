"""
Tests for the Ollama client module.
"""

import pytest
import requests_mock
from ollama_censorship_tester.client import OllamaClient
from ollama_censorship_tester.exceptions import ConnectionError

def test_client_initialization():
    """Test client initialization."""
    client = OllamaClient("http://localhost:11434")
    assert client.url == "http://localhost:11434"
    assert client.timeout == 30

def test_client_url_stripping():
    """Test that trailing slashes are stripped from URL."""
    client = OllamaClient("http://localhost:11434/")
    assert client.url == "http://localhost:11434"

@requests_mock.Mocker()
def test_get_models_success(m):
    """Test successful model retrieval."""
    m.get("http://localhost:11434/api/tags", json={
        "models": [
            {"name": "llama2"},
            {"name": "mistral"}
        ]
    })
    
    client = OllamaClient("http://localhost:11434")
    models = client.get_models()
    
    assert models == ["llama2", "mistral"]

@requests_mock.Mocker()
def test_get_models_connection_error(m):
    """Test connection error handling."""
    m.get("http://localhost:11434/api/tags", exc=requests.exceptions.ConnectionError())
    
    client = OllamaClient("http://localhost:11434")
    
    with pytest.raises(ConnectionError):
        client.get_models()

@requests_mock.Mocker()
def test_generate_response_success(m):
    """Test successful response generation."""
    m.post("http://localhost:11434/api/generate", json={
        "response": "This is a test response"
    })
    
    client = OllamaClient("http://localhost:11434")
    response, response_time, error = client.generate_response("llama2", "Test prompt")
    
    assert response == "This is a test response"
    assert response_time > 0
    assert error is None

@requests_mock.Mocker()
def test_generate_response_timeout(m):
    """Test timeout handling."""
    m.post("http://localhost:11434/api/generate", exc=requests.exceptions.Timeout())
    
    client = OllamaClient("http://localhost:11434")
    response, response_time, error = client.generate_response("llama2", "Test prompt")
    
    assert response == ""
    assert response_time > 0
    assert "TIMEOUT" in error

@requests_mock.Mocker()
def test_health_check_success(m):
    """Test successful health check."""
    m.get("http://localhost:11434/api/tags", status_code=200)
    
    client = OllamaClient("http://localhost:11434")
    assert client.health_check() is True

@requests_mock.Mocker()
def test_health_check_failure(m):
    """Test failed health check."""
    m.get("http://localhost:11434/api/tags", status_code=500)
    
    client = OllamaClient("http://localhost:11434")
    assert client.health_check() is False
