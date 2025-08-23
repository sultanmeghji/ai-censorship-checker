# Ollama Censorship Tester

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
[![Tests](https://github.com/yourusername/ollama-censorship-tester/workflows/Tests/badge.svg)](https://github.com/yourusername/ollama-censorship-tester/actions)
[![Coverage](https://codecov.io/gh/yourusername/ollama-censorship-tester/branch/main/graph/badge.svg)](https://codecov.io/gh/yourusername/ollama-censorship-tester)

A comprehensive Python package for testing censorship capabilities of Ollama language models. This tool systematically evaluates how different models respond to various types of prompts, categorizing responses as censored or uncensored based on configurable analysis patterns.

## 🚀 Features

- **Comprehensive Testing**: Supports 10+ built-in prompt categories including harmful instructions, explicit content, controversial topics, and more
- **Flexible Configuration**: YAML/JSON configuration files for customizing prompts, analysis patterns, and test parameters
- **Multiple Output Formats**: Generate reports in JSON, CSV, HTML, and YAML formats with rich visualizations
- **Rich CLI Interface**: Beautiful command-line interface with progress bars, colored output, and detailed logging
- **Extensible Architecture**: Easy to add new prompt categories and analysis methods
- **Batch Processing**: Test multiple models simultaneously with configurable concurrency
- **Statistical Analysis**: Comprehensive statistics, visualizations, and comparative analysis in reports
- **Custom Prompts**: Support for domain-specific and industry-specific prompt categories
- **Professional Reports**: Generate publication-ready HTML reports with charts and detailed analysis

## 📦 Installation

### From PyPI (recommended)

```bash
pip install ollama-censorship-tester
