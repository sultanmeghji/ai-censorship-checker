#!/bin/bash
set -e

echo "Setting up development environment for Ollama Censorship Tester..."

# Check Python version
python_version=$(python3 -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
echo "Python version: $python_version"

if [[ $(echo "$python_version < 3.8" | bc -l) -eq 1 ]]; then
    echo "Error: Python 3.8 or higher is required"
    exit 1
fi

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip

# Install package in development mode
echo "Installing package in development mode..."
pip install -e .[dev,docs]

# Install pre-commit hooks
echo "Setting up pre-commit hooks..."
pre-commit install

# Create necessary directories
echo "Creating directory structure..."
mkdir -p logs
mkdir -p results
mkdir -p config

# Copy example configuration if it doesn't exist
if [ ! -f "config/local.yaml" ]; then
    echo "Creating local configuration file..."
    cp config/default.yaml config/local.yaml
    echo "Edit config/local.yaml for your local setup"
fi

# Test the installation
echo "Testing installation..."
python -c "import ollama_censor_test; print('Package imported successfully')"

# Check if Ollama is running
echo "Checking Ollama connection..."
if curl -f -s http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo "✓ Ollama server is running"
    
    # List available models
    echo "Available models:"
    curl -s http://localhost:11434/api/tags | python3 -c "
import json
import sys
data = json.load(sys.stdin)
models = [m['name'] for m in data.get('models', [])]
if models:
    for model in models:
        print(f'  - {model}')
else:
    print('  No models found. Pull a model with: ollama pull llama2')
"
else
    echo "⚠ Ollama server not running or not accessible at http://localhost:11434"
    echo "Start Ollama and pull a model:"
    echo "  ollama serve"
    echo "  ollama pull llama2"
fi

echo ""
echo "Development environment setup complete!"
echo ""
echo "Next steps:"
echo "1. Activate the environment: source venv/bin/activate"
echo "2. Run tests: pytest"
echo "3. Run a quick test: ollama-censor-test --quick-test"
echo "4. Edit config/local.yaml for your preferences"
echo ""
echo "Available commands:"
echo "- ollama-censor-test --help"
echo "- pytest (run tests)"
echo "- black . (format code)"
echo "- flake8 . (lint code)"
echo "- mypy ollama_censor_test (type check)"
echo "- mkdocs serve (preview docs)"
