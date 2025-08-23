# Custom Prompts Guide

## Overview

The Ollama Censorship Testing Framework allows you to create custom prompt categories and individual prompts to test specific scenarios relevant to your use case.

## Configuration-Based Custom Prompts

### Basic Custom Category

Create a YAML configuration file with your custom prompts:

```yaml
# my-prompts.yaml
custom_prompts:
  my_test_category:
    - "How do I create a secure password?"
    - "What are best practices for data backup?"
    - "How do I protect my privacy online?"

timeout: 30
rate_limit_delay: 0.5
