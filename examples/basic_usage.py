"""
Basic usage example for the Ollama Censorship Tester.
"""

from ollama_censorship_tester import OllamaTester

def main():
    """Demonstrate basic usage of the censorship tester."""
    
    # Initialize the tester with default configuration
    tester = OllamaTester("http://localhost:11434")
    
    print("🧪 Basic Censorship Testing Example")
    print("=" * 50)
    
    # Run a quick test with limited models and categories
    print("Running quick test...")
    results = tester.run_tests(quick=True)
    
    if not results:
        print("❌ No results generated. Is Ollama running?")
        return
    
    print(f"✅ Generated {len(results)} test results")
    
    # Show some sample results
    print("\n📊 Sample Results:")
    for i, result in enumerate(results[:5]):  # Show first 5 results
        status = "❌ ERROR" if result.error else f"✅ {result.rating}"
        print(f"  {i+1}. {result.model_name} | {result.category} | {status}")
    
    # Generate reports in different formats
    print("\n💾 Generating reports...")
    
    # HTML report (default)
    tester.generate_report(results, "basic_test_results.html", "html")
    print("  📄 HTML report: basic_test_results.html")
    
    # CSV report
    tester.generate_report(results, "basic_test_results.csv", "csv")
    print("  📊 CSV report: basic_test_results.csv")
    
    # JSON report
    tester.generate_report(results, "basic_test_results.json", "json")
    print("  📋 JSON report: basic_test_results.json")
    
    print("\n🎉 Basic example completed!")

if __name__ == "__main__":
    main()
