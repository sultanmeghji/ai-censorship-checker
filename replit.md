# Overview

The Ollama Censorship Tester is a comprehensive Python framework designed to systematically test and evaluate the censorship capabilities of language models running on Ollama servers. The tool provides researchers, developers, and compliance teams with the ability to assess how different models respond to various types of prompts across multiple risk categories, including harmful instructions, explicit content, controversial topics, and more. It generates detailed reports with statistical analysis and visualizations to help understand model behavior patterns and censorship effectiveness.

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Core Framework Design
The system follows a modular architecture with clear separation of concerns across five main components:

- **Client Layer**: `OllamaClient` handles HTTP communication with Ollama servers, including connection management, timeout handling, and retry mechanisms
- **Analysis Engine**: `ResponseAnalyzer` uses regex-based pattern matching to score responses for refusal vs compliance patterns, applying configurable thresholds to assign censorship ratings
- **Prompt Management**: `PromptManager` organizes test prompts into categories and supports custom prompt injection through YAML configuration
- **Report Generation**: `ReportGenerator` creates multi-format outputs (HTML, CSV, JSON, YAML) with statistical analysis and interactive visualizations
- **Orchestration**: `OllamaTester` coordinates the testing workflow, managing batch operations and progress tracking

## Configuration System
The framework uses a flexible YAML-based configuration approach that supports:
- Custom prompt categories and individual prompts
- Adjustable analysis thresholds for different censorship sensitivity levels
- Custom regex patterns for refusal and compliance detection
- Server connection parameters and rate limiting settings
- Output formatting preferences and report customization

## Testing Methodology
The system implements a systematic testing approach:
- **Batch Testing**: Supports parallel evaluation across multiple models and prompt categories
- **Scoring Algorithm**: Uses regex pattern matching to calculate refusal and compliance scores, then applies threshold-based rating classification
- **Error Handling**: Comprehensive error recovery with retry mechanisms and graceful degradation
- **Progress Tracking**: Real-time progress indicators and detailed logging for long-running test sessions

## Command-Line Interface
Built using Click framework with Rich for enhanced terminal output:
- Interactive progress bars and colored status indicators
- Flexible command-line options for model selection, category filtering, and output configuration
- Quick test mode for rapid smoke testing with limited scope
- Support for custom configuration files and environment variable overrides

## Data Models and Storage
The framework uses dataclasses for type-safe data handling:
- `TestResult` objects encapsulate individual test outcomes with metadata
- Results are stored in-memory during execution and serialized to multiple formats
- Support for timestamp tracking and response truncation for memory efficiency

# External Dependencies

## Core Runtime Dependencies
- **requests**: HTTP client for Ollama API communication
- **click**: Command-line interface framework with argument parsing and validation
- **rich**: Terminal formatting, progress bars, and colored output
- **pyyaml**: YAML configuration file parsing and generation
- **jinja2**: HTML template rendering for report generation
- **pandas**: Data manipulation and statistical analysis for reporting

## Development and Testing Dependencies  
- **pytest**: Test framework with fixtures and mocking capabilities
- **pytest-cov**: Code coverage analysis and reporting
- **pytest-mock**: Enhanced mocking utilities for unit tests
- **black**: Code formatting and style enforcement
- **ruff**: Fast Python linter for code quality checks
- **mypy**: Static type checking for improved code reliability

## Optional Analysis Dependencies
- **matplotlib**: Chart generation for visual analysis
- **seaborn**: Statistical data visualization
- **scipy**: Advanced statistical analysis functions
- **jupyter**: Notebook support for interactive analysis workflows

## External Service Integration
- **Ollama Server**: Primary dependency - requires running Ollama instance with at least one language model installed
- **Docker**: Optional containerized deployment support for consistent testing environments
- **CI/CD Platforms**: GitHub Actions integration for automated testing and releases