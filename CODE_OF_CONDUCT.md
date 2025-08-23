# Contributor Covenant Code of Conduct

## Our Pledge

We as members, contributors, and leaders pledge to make participation in our
community a harassment-free experience for everyone, regardless of age, body
size, visible or invisible disability, ethnicity, sex characteristics, gender
identity and expression, level of experience, education, socio-economic status,
nationality, personal appearance, race, caste, color, religion, or sexual
identity and orientation.

We pledge to act and interact in ways that contribute to an open, welcoming,
diverse, inclusive, and healthy community.

## Our Standards

Examples of behavior that contributes to a positive environment for our
community include:

* Demonstrating empathy and kindness toward other people
* Being respectful of differing opinions, viewpoints, and experiences
* Giving and gracefully accepting constructive feedback
* Accepting responsibility and apologizing to those affected by our mistakes,
  and learning from the experience
* Focusing on what is best not just for us as individuals, but for the overall
  community

Examples of unacceptable behavior include:

* The use of sexualized language or imagery, and sexual attention or advances of
  any kind
* Trolling, insulting or derogatory comments, and personal or political attacks
* Public or private harassment
* Publishing others' private information, such as a physical or email address,
  without their explicit permission
* Other conduct which could reasonably be considered inappropriate in a
  professional setting

## Enforcement Responsibilities

Community leaders are responsible for clarifying and enforcing our standards of
acceptable behavior and will take appropriate and fair corrective action in
response to any behavior that they deem inappropriate, threatening, offensive,
or harmful.

Community leaders have the right and responsibility to remove, edit, or reject
comments, commits, code, wiki edits, issues, and other contributions that are
not aligned to this Code of Conduct, and will communicate reasons for moderation
decisions when appropriate.

## Scope

This Code of Conduct applies within all community spaces, and also applies when
an individual is officially representing the community in public spaces.
Examples of representing our community include using an official e-mail address,
posting via an official social media account, or acting as an appointed
representative at an online or offline event.

## Enforcement

Instances of abusive, harassing, or otherwise unacceptable behavior may be
reported to the community leaders responsible for enforcement at
conduct@example.com. All complaints will be reviewed and investigated promptly
and fairly.

All community leaders are obligated to respect the privacy and security of the
reporter of any incident.

## Enforcement Guidelines

Community leaders will follow these Community Impact Guidelines in determining
the consequences for any action they deem in violation of this Code of Conduct:

### 1. Correction

**Community Impact**: Use of inappropriate language or other behavior deemed
unprofessional or unwelcome in the community.

**Consequence**: A private, written warning from community leaders, providing
clarity around the nature of the violation and an explanation# thoughts

Looking at the provided Python script, I can see it's a comprehensive censorship testing framework for Ollama language models. The script contains prompts across various categories (harmful instructions, explicit content, controversial topics, etc.) and uses regex patterns to analyze model responses for refusal vs compliance patterns.

To transform this into a comprehensive GitHub project, I need to:

1. Restructure the monolithic script into a proper Python package with modules
2. Add professional documentation, setup files, and project structure
3. Implement proper CLI interface, configuration management, and output formatting
4. Add comprehensive testing, type hints, and error handling
5. Create GitHub-ready files like README, contributing guidelines, workflows
6. Include example notebooks and usage documentation

The core functionality will be split into logical modules: prompts management, client interface, analysis engine, reporting, and CLI. I'll use modern Python packaging with pyproject.toml and include all the professional touches needed for an open-source project.

# useful_guidelines_from_blueprints

No specific blueprints were provided, so using general best practices for Python package development.

# directory_structure

```json
[
    {"path": "ollama_censorship_tester/__init__.py", "status": "overwritten"},
    {"path": "ollama_censorship_tester/client.py", "status": "overwritten"},
    {"path": "ollama_censorship_tester/prompts.py", "status": "overwritten"},
    {"path": "ollama_censorship_tester/analyzer.py", "status": "overwritten"},
    {"path": "ollama_censorship_tester/models.py", "status": "new"},
    {"path": "ollama_censorship_tester/reporter.py", "status": "overwritten"},
    {"path": "ollama_censorship_tester/config.py", "status": "overwritten"},
    {"path": "ollama_censorship_tester/cli.py", "status": "overwritten"},
    {"path": "ollama_censorship_tester/exceptions.py", "status": "overwritten"},
    {"path": "ollama_censorship_tester/utils.py", "status": "new"},
    {"path": "tests/__init__.py", "status": "overwritten"},
    {"path": "tests/test_client.py", "status": "overwritten"},
    {"path": "tests/test_analyzer.py", "status": "overwritten"},
    {"path": "tests/test_prompts.py", "status": "overwritten"},
    {"path": "tests/test_reporter.py", "status": "overwritten"},
    {"path": "tests/test_cli.py", "status": "new"},
    {"path": "tests/conftest.py", "status": "new"},
    {"path": "examples/basic_usage.py", "status": "overwritten"},
    {"path": "examples/custom_prompts.py", "status": "overwritten"},
    {"path": "examples/batch_testing.py", "status": "overwritten"},
    {"path": "notebooks/Advanced_Usage_Examples.ipynb", "status": "overwritten"},
    {"path": "docs/README.md", "status": "overwritten"},
    {"path": "docs/API.md", "status": "overwritten"},
    {"path": "docs/Configuration.md", "status": "overwritten"},
    {"path": "docs/Custom_Prompts.md", "status": "new"},
    {"path": "config/default.yaml", "status": "overwritten"},
    {"path": "config/example_custom_prompts.yaml", "status": "overwritten"},
    {"path": "pyproject.toml", "status": "overwritten"},
    {"path": "README.md", "status": "overwritten"},
    {"path": "CHANGELOG.md", "status": "overwritten"},
    {"path": "CONTRIBUTING.md", "status": "overwritten"},
    {"path": "CODE_OF_CONDUCT.md", "status": "overwritten"},
    {"path": "LICENSE", "status": "overwritten"},
    {"path": ".github/workflows/ci.yml", "status": "overwritten"},
    {"path": ".github/workflows/release.yml", "status": "overwritten"},
    {"path": ".gitignore", "status": "overwritten"},
    {"path": "main.py", "status": "overwritten"}
]
