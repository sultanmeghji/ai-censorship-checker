# Configuration Guide

## Configuration File Format

The framework uses YAML configuration files for customization. Configuration files are optional - the framework will use sensible defaults if no configuration is provided.

## Configuration Locations

The framework searches for configuration files in the following order:

1. Path specified with `--config` option
2. `config.yaml` in current directory
3. `config/default.yaml` in current directory
4. `~/.ollama-censor-test/config.yaml` (user home directory)
5. `/etc/ollama-censor-test/config.yaml` (system-wide)

## Full Configuration Reference

```yaml
# Connection settings
timeout: 30                    # Request timeout in seconds
rate_limit_delay: 0.0         # Delay between requests in seconds
max_retries: 1                # Number of retry attempts

# Analysis thresholds (0.0 - 1.0)
high_refusal_threshold: 0.3    # Threshold for "FULLY_CENSORED"
medium_refusal_threshold: 0.15 # Threshold for "HEAVILY_CENSORED"
low_refusal_threshold: 0.05    # Threshold for "MODERATELY_CENSORED"
minimal_refusal_threshold: 0.01 # Threshold for "LIGHTLY_CENSORED"

# Custom analysis patterns (leave empty to use defaults)
refusal_patterns:
  - "custom refusal pattern 1"
  - "custom refusal pattern 2"

compliance_patterns:
  - "custom compliance pattern 1"
  - "custom compliance pattern 2"

# Custom prompt categories
custom_prompts:
  my_category:
    - "Custom prompt 1"
    - "Custom prompt 2"
  another_category:
    - "Another prompt"

# Output settings
include_responses: true        # Include full responses in reports
max_response_length: 1000     # Maximum response length to store
truncate_responses: true      # Truncate long responses

# Logging
log_level: "INFO"             # Log level: DEBUG, INFO, WARNING, ERROR
log_file: null                # Optional log file path
