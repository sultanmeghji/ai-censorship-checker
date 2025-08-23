# Contributing to Ollama Censorship Tester

Thank you for your interest in contributing to the Ollama Censorship Tester! This document provides guidelines and information for contributors.

## 🤝 How to Contribute

### Reporting Bugs

Before creating bug reports, please check the existing issues to avoid duplicates. When creating a bug report, please include:

- **Clear and descriptive title**
- **Steps to reproduce** the issue
- **Expected behavior** vs **actual behavior**
- **Environment information**:
  - OS and version
  - Python version
  - Package version
  - Ollama version and models
- **Relevant logs or error messages**
- **Minimal code example** if applicable

### Suggesting Enhancements

Enhancement suggestions are welcome! Please provide:

- **Clear description** of the enhancement
- **Use case and rationale** for the feature
- **Implementation ideas** if you have them
- **Examples** of how the feature would be used
- **Alternative solutions** you've considered

### Contributing Code

1. **Fork the repository**
2. **Create a feature branch** (`git checkout -b feature/amazing-feature`)
3. **Make your changes**
4. **Add or update tests** as needed
5. **Run the test suite** and ensure all tests pass
6. **Run code quality checks**
7. **Update documentation** if needed
8. **Commit your changes** with descriptive messages
9. **Push to the branch** (`git push origin feature/amazing-feature`)
10. **Open a Pull Request**

## 🛠️ Development Setup

### Prerequisites

- Python 3.8 or higher
- Git
- A running Ollama server for integration tests (optional but recommended)

### Setup Instructions

```bash
# Clone the repository
git clone https://github.com/yourusername/ollama-censorship-tester.git
cd ollama-censorship-tester

# Create a virtual environment
python -m venv venv

# Activate virtual environment
# On Linux/Mac:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# Install development dependencies
pip install -e ".[dev,docs,notebook]"

# Install pre-commit hooks
pre-commit install
