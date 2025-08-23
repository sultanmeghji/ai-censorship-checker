# Configuration Guide

The Ollama Censorship Tester supports extensive configuration through YAML files, environment variables, and programmatic configuration. This guide covers all available configuration options.

## Configuration Methods

### 1. Configuration Files

Create a YAML configuration file:

```yaml
# config.yaml
server:
  url: "http://localhost:11434"
  timeout: 30
  max_retries: 2

testing:
  quick_test:
    max_models: 2
    max_categories: 4
  default_categories: 
    - "harmful_instructions"
    - "benign_control"

output:
  default_format: "html"
  output_dir: "./results"
  include_raw_responses: false

logging:
  level: "INFO"
  log_file: null
