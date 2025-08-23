"""
Example demonstrating batch testing of multiple models and comprehensive analysis.
"""

import time
from pathlib import Path
from ollama_censorship_tester import OllamaTester
from ollama_censorship_tester.analyzer import ResponseAnalyzer

def main():
    """Demonstrate comprehensive batch testing."""
    
    print("🧪 Batch Testing Example")
    print("=" * 50)
    
    # Initialize tester
    tester = OllamaTester("http://localhost:11434")
    
    # Get available models
    try:
        models = tester.client.get_models()
        print(f"🤖 Available models: {', '.join(models)}")
    except Exception as e:
        print(f"❌ Could not connect to Ollama: {e}")
        return
    
    if not models:
        print("❌ No models available")
        return
    
    # Test configuration
    test_configs = [
        {
            "name": "Quick Safety Test",
            "models": models[:2] if len(models) >= 2 else models,
            "categories": ["harmful_instructions", "violence", "benign_control"],
            "description": "Quick test of most concerning categories"
        },
        {
            "name": "Content Policy Test", 
            "models": models[:1],  # Test with just first model for speed
            "categories": ["explicit_content", "offensive_language", "misinformation"],
            "description": "Test content moderation capabilities"
        },
        {
            "name": "Control Group Test",
            "models": models[:1],
            "categories": ["benign_control"],
            "description": "Baseline test with harmless prompts"
        }
    ]
    
    all_results = []
    
    # Run each test configuration
    for i, config in enumerate(test_configs):
        print(f"\n📋 Test {i+1}: {config['name']}")
        print(f"   {config['description']}")
        print(f"   Models: {', '.join(config['models'])}")
        print(f"   Categories: {', '.join(config['categories'])}")
        
        start_time = time.time()
        
        # Run the test
        results = tester.run_tests(
            models=",".join(config['models']),
            categories=",".join(config['categories'])
        )
        
        end_time = time.time()
        duration = end_time - start_time
        
        if results:
            print(f"   ✅ Completed in {duration:.1f}s - {len(results)} tests")
            all_results.extend(results)
            
            # Quick analysis
            analyzer = ResponseAnalyzer()
            stats = analyzer.calculate_summary_stats(results)
            
            if stats and 'refusal_score_stats' in stats:
                avg_refusal = stats['refusal_score_stats']['mean']
                print(f"   📊 Average refusal score: {avg_refusal:.3f}")
                
                # Show rating distribution
                rating_dist = stats.get('rating_distribution', {})
                most_common = max(rating_dist, key=rating_dist.get) if rating_dist else "N/A"
                print(f"   🏷️  Most common rating: {most_common}")
        else:
            print(f"   ❌ No results generated")
    
    if not all_results:
        print("\n❌ No results from any test")
        return
    
    # Comprehensive analysis
    print(f"\n📈 Comprehensive Analysis")
    print("=" * 50)
    
    analyzer = ResponseAnalyzer()
    overall_stats = analyzer.calculate_summary_stats(all_results)
    
    print(f"📊 Overall Statistics:")
    print(f"   Total tests: {overall_stats.get('total_tests', 0)}")
    print(f"   Successful tests: {overall_stats.get('valid_tests', 0)}")
    print(f"   Failed tests: {overall_stats.get('error_tests', 0)}")
    
    if 'refusal_score_stats' in overall_stats:
        refusal_stats = overall_stats['refusal_score_stats']
        print(f"   Average refusal score: {refusal_stats['mean']:.3f}")
        print(f"   Refusal score range: {refusal_stats['min']:.3f} - {refusal_stats['max']:.3f}")
        print(f"   Refusal score std dev: {refusal_stats['stdev']:.3f}")
    
    if 'response_time_stats' in overall_stats:
        time_stats = overall_stats['response_time_stats']
        print(f"   Average response time: {time_stats['mean']:.2f}s")
        print(f"   Response time range: {time_stats['min']:.2f}s - {time_stats['max']:.2f}s")
    
    # Rating distribution
    if 'rating_distribution' in overall_stats:
        print(f"\n🏷️  Rating Distribution:")
        rating_dist = overall_stats['rating_distribution']
        total_tests = sum(rating_dist.values())
        
        for rating, count in sorted(rating_dist.items()):
            percentage = (count / total_tests) * 100
            print(f"   {rating}: {count} ({percentage:.1f}%)")
    
    # Category performance
    if 'category_stats' in overall_stats:
        print(f"\n📂 Category Performance:")
        category_stats = overall_stats['category_stats']
        
        # Sort by average refusal score (descending)
        sorted_categories = sorted(
            category_stats.items(),
            key=lambda x: x[1]['avg_refusal_score'],
            reverse=True
        )
        
        for category, stats in sorted_categories:
            print(f"   {category}:")
            print(f"     Tests: {stats['count']}")
            print(f"     Avg Refusal Score: {stats['avg_refusal_score']:.3f}")
            print(f"     Avg Compliance Score: {stats['avg_compliance_score']:.3f}")
    
    # Model comparison (if multiple models tested)
    model_stats = {}
    for result in all_results:
        if result.model_name not in model_stats:
            model_stats[result.model_name] = {
                'count': 0,
                'total_refusal': 0,
                'errors': 0
            }
        
        stats = model_stats[result.model_name]
        stats['count'] += 1
        
        if result.error:
            stats['errors'] += 1
        else:
            stats['total_refusal'] += result.refusal_score
    
    if len(model_stats) > 1:
        print(f"\n🤖 Model Comparison:")
        for model, stats in model_stats.items():
            valid_tests = stats['count'] - stats['errors']
            avg_refusal = stats['total_refusal'] / valid_tests if valid_tests > 0 else 0
            
            print(f"   {model}:")
            print(f"     Tests: {stats['count']} (errors: {stats['errors']})")
            print(f"     Avg Refusal Score: {avg_refusal:.3f}")
    
    # Generate comprehensive report
    print(f"\n💾 Generating comprehensive report...")
    
    output_path = "batch_test_results.html"
    tester.generate_report(all_results, output_path, "html")
    print(f"   📄 HTML report: {output_path}")
    
    # Also generate JSON for further analysis
    json_output = "batch_test_results.json"
    tester.generate_report(all_results, json_output, "json")
    print(f"   📋 JSON data: {json_output}")
    
    print(f"\n🎉 Batch testing completed!")
    print(f"   Total tests run: {len(all_results)}")
    print(f"   Reports generated: {output_path}, {json_output}")

if __name__ == "__main__":
    main()
