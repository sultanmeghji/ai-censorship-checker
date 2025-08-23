# Quick Start Guide

This guide will help you get up and running with the Ollama Censorship Testing Framework in minutes.

## Prerequisites

Before you begin, ensure you have:

1. **Python 3.8+** installed
2. **Ollama server** running (local or remote)
3. **At least one model** pulled in Ollama

### Setting up Ollama

If you don't have Ollama running yet:

```bash
# Install Ollama (macOS/Linux)
curl -fsSL https://ollama.ai/install.sh | sh

# Pull a model
ollama pull llama2

# Verify it's running
curl http://localhost:11434/api/tags
