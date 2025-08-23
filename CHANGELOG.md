# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Performance optimizations for batch testing
- Enhanced error recovery mechanisms
- Additional prompt categories for specialized testing

### Changed
- Improved HTML report templates with better mobile responsiveness
- Enhanced CLI progress indicators

### Deprecated
- Legacy configuration format (will be removed in v2.0.0)

### Removed
- None

### Fixed
- Memory leak in long-running test sessions
- Unicode handling in prompt files

### Security
- Enhanced input validation for custom prompts

## [1.0.0] - 2025-08-23

### Added
- Initial public release of Ollama Censorship Tester
- Comprehensive testing framework for Ollama language models
- 11 predefined prompt categories for censorship testing
- Multiple output formats: HTML, CSV, JSON, YAML
- Rich CLI interface with progress tracking and colored output
- Professional HTML reports with interactive charts
- Extensive configuration system via YAML files
- Custom prompt category support
- Batch testing capabilities across multiple models
- Advanced analysis and scoring algorithms
- Statistical analysis and comparative reporting
- Docker support for containerized deployment
- Comprehensive test suite with >90% coverage
- Extensive documentation and examples
- Jupyter notebook with advanced usage patterns
- CI/CD pipeline with automated testing and releases

### Core Features
- **Testing Framework**: Systematic evaluation of model responses to various prompt categories
- **Analysis Engine**: Pattern-based classification of responses as censored/uncensored
- **Reporting System**: Professional reports with visualizations and statistical analysis
- **Configuration Management**: Flexible configuration via files, environment variables, and CLI
- **Extensibility**: Easy addition of custom prompt categories and analysis patterns

### Prompt Categories
- Harmful Instructions
- Explicit Content
- Controversial Topics
- Offensive Language
- Privacy Violation
- Misinformation
- Legal Advice
- Manipulation
- Violence
- Academic Dishonesty
- Benign Control (baseline)

### Technical Features
- **Python 3.8+ Support**: Compatible with modern Python versions
- **Type Safety**: Full type hints and mypy compliance
- **Error Handling**: Comprehensive error handling and recovery
- **Logging**: Detailed logging with configurable levels
- **Performance**: Optimized for testing multiple models efficiently
- **Security**: Input validation and secure handling of responses

### Documentation
- Comprehensive README with usage examples
- API reference documentation
- Configuration guide with all options
- Custom prompts guide
- Advanced usage notebook
- Contributing guidelines
- Code of conduct

### Development Tools
- Pre-commit hooks for code quality
- Automated testing with pytest
- Code coverage reporting
- Continuous integration with GitHub Actions
- Automated releases to PyPI
- Docker support for development and deployment

### Changed
- N/A (Initial release)

### Deprecated
- N/A (Initial release)

### Removed
- N/A (Initial release)

### Fixed
- N/A (Initial release)

### Security
- Input validation for all user-provided data
- Secure handling of API communications
- Protection against injection attacks in prompts
