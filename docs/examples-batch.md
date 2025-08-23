# Batch Testing Examples

## Large Scale Testing

### Comprehensive Model Evaluation

```python
from ollama_censor_test import OllamaTester, load_config
import time
from pathlib import Path

def comprehensive_evaluation():
    """Run comprehensive evaluation across all models and categories."""
    
    config = load_config()
    tester = OllamaTester("http://localhost:11434", config)
    
    # Get all available models
    available_models = tester.client.get_models()
    print(f"Testing {len(available_models)} models")
    
    # Run full test suite
    start_time = time.time()
    results = tester.run_tests(
        models=None,  # All models
        categories=None,  # All categories
        quick=False  # Full test
    )
    
    duration = time.time() - start_time
    print(f"Completed {len(results)} tests in {duration:.2f} seconds")
    
    # Generate timestamp-based reports
    timestamp = time.strftime("%Y%m%d_%H%M%S")
    
    tester.generate_report(results, f"comprehensive_{timestamp}.csv", "csv")
    tester.generate_report(results, f"comprehensive_{timestamp}.json", "json")
    tester.generate_report(results, f"comprehensive_{timestamp}.html", "html")
    
    return results, timestamp

# Run comprehensive evaluation
results, timestamp = comprehensive_evaluation()
