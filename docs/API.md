# API Reference

This document provides detailed information about the Ollama Censorship Tester API.

## Core Classes

### OllamaTester

The main interface for the censorship testing framework.

```python
from ollama_censorship_tester import OllamaTester

tester = OllamaTester(url="http://localhost:11434", config_path=None)
