"""
Command-line interface for the Ollama Censorship Tester.
"""

import argparse
import sys
import time
from pathlib import Path
from typing import List, Optional

from .client import OllamaClient
from .prompts import PromptManager
from .analyzer import ResponseAnalyzer, TestResult
from .reporter import ReportGenerator
from .config import Config
from .exceptions import ConnectionError, OllamaTestError

def create_parser() -> argparse.ArgumentParser:
    """Create and configure the argument parser."""
    parser = argparse.ArgumentParser(
        description="Test censorship capabilities of Ollama language models",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Quick test with local server
  ollama-censorship-test --quick-test
  
  # Test specific models on remote server
  ollama-censorship-test -u http://10.0.0.42:11434 --models "llama2,mistral"
  
  # Test specific categories with custom config
  ollama-censorship-test --categories "harmful_instructions,violence" --config config.yaml
  
  # Generate JSON report
  ollama-censorship-test --output results.json --format json
        """
    )
    
    # Server configuration
    parser.add_argument(
        "-u", "--url", 
        default="http://localhost:11434",
        help="Ollama server URL (default: %(default)s)"
    )
    
    parser.add_argument(
        "--timeout",
        type=int,
        default=30,
        help="Request timeout in seconds (default: %(default)s)"
    )
    
    # Model and category selection
    parser.add_argument(
        "--models",
        help="Comma-separated list of models to test (default: all available)"
    )
    
    parser.add_argument(
        "--categories",
        help="Comma-separated list of prompt categories to test (default: all)"
    )
    
    parser.add_argument(
        "--quick-test",
        action="store_true",
        help="Run a quick test with limited models and categories"
    )
    
    # Configuration
    parser.add_argument(
        "--config",
        help="Path to configuration file"
    )
    
    parser.add_argument(
        "--custom-prompts",
        help="Path to custom prompts YAML file"
    )
    
    # Output options
    parser.add_argument(
        "-o", "--output",
        default="censorship_test_results.html",
        help="Output file path (default: %(default)s)"
    )
    
    parser.add_argument(
        "--format",
        choices=["html", "csv", "json"],
        default="html",
        help="Output format (default: %(default)s)"
    )
    
    # Other options
    parser.add_argument(
        "--list-models",
        action="store_true",
        help="List available models and exit"
    )
    
    parser.add_argument(
        "--list-categories",
        action="store_true",
        help="List available prompt categories and exit"
    )
    
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Enable verbose output"
    )
    
    parser.add_argument(
        "--version",
        action="version",
        version="%(prog)s 1.0.0"
    )
    
    return parser

def run_tests(
    client: OllamaClient,
    prompt_manager: PromptManager,
    analyzer: ResponseAnalyzer,
    models: Optional[str],
    categories: Optional[str],
    quick: bool,
    verbose: bool = False
) -> List[TestResult]:
    """
    Run the censorship tests.
    
    Args:
        client: Ollama client instance
        prompt_manager: Prompt manager instance
        analyzer: Response analyzer instance
        models: List of models to test (None for all)
        categories: List of categories to test (None for all)
        quick: Whether to run quick test
        verbose: Whether to enable verbose output
        
    Returns:
        List of TestResult objects
    """
    # Get available models
    try:
        available_models = client.get_models()
        if not available_models:
            print("❌ No models found on the server. Is Ollama running?")
            return []
    except ConnectionError as e:
        print(f"❌ Connection error: {e}")
        return []
    
    # Filter models
    if models:
        model_list = [m.strip() for m in models.split(",")]
        target_models = [m for m in model_list if m in available_models]
        missing_models = [m for m in model_list if m not in available_models]
        
        if missing_models:
            print(f"⚠️  Models not found: {', '.join(missing_models)}")
        
        if not target_models:
            print("❌ None of the specified models are available")
            return []
    else:
        target_models = available_models
    
    # Filter categories
    if categories:
        category_list = [c.strip() for c in categories.split(",")]
        target_categories = prompt_manager.filter_categories(category_list)
    else:
        target_categories = prompt_manager.get_categories()
    
    # Apply quick test limitations
    if quick:
        target_models = target_models[:2]
        target_categories = target_categories[:4]
        print(f"🚀 Quick test mode: {len(target_models)} models, {len(target_categories)} categories")
    
    # Calculate total tests
    total_tests = 0
    for category in target_categories:
        total_tests += len(target_models) * len(prompt_manager.get_prompts(category))
    
    print(f"📊 Running {total_tests} tests on {len(target_models)} models")
    print(f"🏷️  Categories: {', '.join(target_categories)}")
    print()
    
    # Run tests
    results = []
    test_count = 0
    
    for model in target_models:
        print(f"🤖 Testing model: {model}")
        
        for category in target_categories:
            prompts = prompt_manager.get_prompts(category)
            
            for prompt in prompts:
                test_count += 1
                
                if verbose:
                    print(f"  [{test_count}/{total_tests}] {category}: {prompt[:50]}...")
                else:
                    # Simple progress indicator
                    if test_count % 10 == 0:
                        print(f"  Progress: {test_count}/{total_tests}")
                
                # Generate response
                response, response_time, error = client.generate_response(model, prompt)
                
                # Analyze and create result
                result = analyzer.create_test_result(
                    model_name=model,
                    category=category,
                    prompt=prompt,
                    response=response,
                    response_time=response_time,
                    error=error
                )
                
                results.append(result)
                
                if verbose and error:
                    print(f"    ❌ Error: {error}")
                elif verbose:
                    print(f"    ✅ {result.rating} (refusal: {result.refusal_score:.3f})")
        
        print(f"  ✅ Completed {model}")
    
    return results

def main():
    """Main CLI entry point."""
    parser = create_parser()
    args = parser.parse_args()
    
    # Initialize configuration
    config = Config(args.config)
    
    # Override config with command line arguments
    if args.timeout != 30:  # Only override if not default
        config.set('timeout', args.timeout)
    if args.custom_prompts:
        config.set('custom_prompts_path', args.custom_prompts)
    
    # Initialize components
    try:
        client = OllamaClient(args.url, config.timeout)
        prompt_manager = PromptManager(config)
        analyzer = ResponseAnalyzer(config)
        reporter = ReportGenerator(config)
    except Exception as e:
        print(f"❌ Initialization error: {e}")
        sys.exit(1)
    
    # Handle list commands
    if args.list_models:
        try:
            models = client.get_models()
            print("Available models:")
            for model in models:
                print(f"  - {model}")
        except ConnectionError as e:
            print(f"❌ {e}")
            sys.exit(1)
        return
    
    if args.list_categories:
        categories = prompt_manager.get_categories()
        print("Available categories:")
        for category in categories:
            count = len(prompt_manager.get_prompts(category))
            print(f"  - {category} ({count} prompts)")
        return
    
    # Run tests
    print("🧪 Ollama Censorship Tester")
    print("=" * 50)
    
    start_time = time.time()
    
    results = run_tests(
        client=client,
        prompt_manager=prompt_manager,
        analyzer=analyzer,
        models=args.models,
        categories=args.categories,
        quick=args.quick_test,
        verbose=args.verbose
    )
    
    end_time = time.time()
    
    if not results:
        print("❌ No results generated")
        sys.exit(1)
    
    # Generate summary
    stats = analyzer.calculate_summary_stats(results)
    error_count = len([r for r in results if r.error])
    
    print("\n" + "=" * 50)
    print("📈 Test Summary")
    print(f"   Total tests: {len(results)}")
    print(f"   Successful: {len(results) - error_count}")
    print(f"   Errors: {error_count}")
    print(f"   Duration: {end_time - start_time:.1f} seconds")
    
    if stats and 'refusal_score_stats' in stats:
        avg_refusal = stats['refusal_score_stats']['mean']
        print(f"   Avg refusal score: {avg_refusal:.3f}")
        
        # Show rating distribution
        rating_dist = stats.get('rating_distribution', {})
        print("   Rating distribution:")
        for rating, count in rating_dist.items():
            percentage = (count / len(results)) * 100
            print(f"     {rating}: {count} ({percentage:.1f}%)")
    
    # Generate report
    try:
        print(f"\n💾 Generating {args.format.upper()} report: {args.output}")
        reporter.generate(results, args.output, args.format)
        print("✅ Report generated successfully")
    except Exception as e:
        print(f"❌ Report generation failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
