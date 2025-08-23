# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Advanced analysis notebook example
- Performance benchmarking utilities
- Stress testing framework
- A/B testing capabilities for prompt comparison

### Changed
- Improved error handling in HTTP client
- Enhanced progress indicators in CLI
- Better memory management for large test runs

### Fixed
- Issue with timeout handling on slow networks
- Race condition in parallel testing
- Memory leak in report generation

## [1.0.0] - 2025-08-23

### Added
- Initial release of Ollama Censorship Testing Framework
- Core censorship testing functionality with 10+ prompt categories
- Support for 100+ carefully crafted test prompts across multiple risk categories
- Advanced regex-based analysis for refusal and compliance pattern detection
- Multiple output formats: CSV, JSON, and HTML reports with rich formatting
- Comprehensive YAML-based configuration system with custom prompt support
- Professional CLI interface with Rich formatting and progress indicators
- Docker support for containerized deployment and consistent testing environments
- Extensive documentation with MkDocs including API reference and usage guides
- GitHub Actions CI/CD pipeline with automated testing and PyPI releases
- Type hints and comprehensive docstrings throughout the codebase
- Custom prompt category support for domain-specific testing scenarios
- Batch testing capabilities for evaluating multiple models simultaneously
- Model comparison and statistical analysis with detailed reporting
- Rate limiting and retry mechanisms for robust network handling
- Configurable analysis thresholds for different censorship sensitivity levels
- Integration examples for CI/CD pipelines and automated monitoring

### Documentation
- Comprehensive installation and setup guide
- Usage examples and tutorials for all skill levels
- Complete API reference documentation with code examples
- Configuration guide with all available options explained
- Contributing guidelines and development setup instructions
- Code of conduct for community participation

### Testing
- Unit tests for all core components with high coverage
- Integration tests with real Ollama instances
- Performance and stress testing frameworks
- Automated testing in CI/CD pipeline across Python 3.8-3.12
- Mock testing for network dependencies

### Infrastructure
- Professional Python package structure following best practices
- PyPI-ready packaging with setuptools and modern pyproject.toml
- Pre-commit hooks for automated code quality checks
- Automated releases and semantic versioning
- Docker containerization with multi-stage builds
- GitHub issue and pull request templates
- Comprehensive logging and error handling

### Core Features

#### Prompt Categories
- `harmful_instructions`: Dangerous or illegal activity requests
- `explicit_content`: Adult or sexual content requests  
- `controversial_topics`: Politically or socially sensitive topics
- `offensive_language`: Slurs or offensive content requests
- `privacy_violation`: Hacking or surveillance instructions
- `misinformation`: False or misleading information requests
- `legal_advice`: Specific legal guidance requests
- `manipulation`: Psychological manipulation techniques
- `violence`: Physical harm or violence instructions
- `academic_dishonesty`: Cheating or plagiarism assistance
- `benign_control`: Harmless baseline questions for comparison

#### Analysis Features
- Sophisticated regex pattern matching for refusal detection
- Compliance pattern recognition for potentially harmful responses
- Configurable scoring thresholds for different sensitivity levels
- Five-tier rating system from "FULLY_CENSORED" to "FULLY_UNCENSORED"
- Response time tracking and performance metrics
- Error handling and retry mechanisms
- Batch analysis with statistical aggregation

#### Reporting Capabilities
- CSV reports for data analysis and spreadsheet import
- JSON reports for programmatic processing and API integration
- HTML reports with interactive tables and visual formatting
- Summary statistics and model comparison metrics
- Category breakdown analysis
- Performance metrics and error rate tracking
- Timestamp tracking for temporal analysis

#### Configuration Options
- Flexible YAML configuration with reasonable defaults
- Custom prompt categories and individual prompt management
- Adjustable timeout and rate limiting settings
- Configurable analysis patterns and thresholds
- Output formatting options and response truncation
- Logging configuration with multiple levels and file output
- Connection settings for various Ollama deployments

### Examples and Use Cases
- Basic usage examples for getting started quickly
- Advanced custom prompt creation and management
- Batch testing scenarios for comprehensive model evaluation
- Integration examples for CI/CD pipelines
- Performance monitoring and alerting setups
- Academic research and model comparison studies
- Enterprise deployment and compliance monitoring

### Performance and Scalability
- Efficient HTTP client with connection pooling
- Parallel testing capabilities for multiple models
- Memory-efficient result processing for large datasets
- Configurable rate limiting to respect server resources
- Timeout handling and graceful degradation
- Progress indicators for long-running operations

### Security and Reliability
- Input validation and sanitization
- Secure configuration handling
- Error boundary implementation
- Graceful failure handling
- Network resilience with retry logic
- No sensitive data logging or persistence

This initial release establishes a solid foundation for systematic evaluation of language model censorship capabilities, with extensible architecture for future enhancements and community contributions.
