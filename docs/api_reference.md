# API Reference

## Core Classes

### OllamaTester

Main orchestrator class for running censorship tests.

```python
class OllamaTester:
    def __init__(self, url: str, config: Config)
    def run_tests(
        self,
        models: Optional[List[str]] = None,
        categories: Optional[List[str]] = None,
        quick: bool = False
    ) -> List[TestResult]
    def generate_report(
        self, 
        results: List[TestResult], 
        output_path: str, 
        format: str = "csv"
    ) -> None
