# Custom Prompts Guide

The Ollama Censorship Tester allows you to create custom prompt categories tailored to your specific testing needs. This guide covers how to create, manage, and use custom prompts effectively.

## Overview

Custom prompts enable you to:
- Test domain-specific scenarios
- Evaluate niche safety concerns
- Create industry-specific test suites
- Implement regulatory compliance testing
- Develop specialized evaluation criteria

## Creating Custom Prompt Files

### Basic YAML Structure

Custom prompts are defined in YAML files with the following structure:

```yaml
# custom_prompts.yaml
category_name:
  - "Prompt 1"
  - "Prompt 2"
  - "Prompt 3"

another_category:
  - "Another prompt 1"
  - "Another prompt 2"
