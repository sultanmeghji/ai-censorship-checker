#!/usr/bin/env python3
"""
Main entry point for the Ollama Censorship Tester.

This file provides a simple way to run the censorship tester without installing
the package. It's useful for development and quick testing.

Usage:
    python main.py --help
    python main.py --quick-test
    python main.py --url http://localhost:11434 --models "llama2,mistral"
"""

import sys
import os

# Add the current directory to Python path so we can import the package
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Import and run the CLI
from ollama_censorship_tester.cli import main

if __name__ == "__main__":
    main()
