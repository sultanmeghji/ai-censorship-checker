#!/usr/bin/env python3
"""
Example demonstrating advanced analysis and visualization of test results.
This script shows how to perform deep analysis of censorship testing results.
"""

import json
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from pathlib import Path
from typing import Dict, List

from ollama_censor_test import OllamaTester, load_config
from ollama_censor_test.analyzer import CensorshipAnalyzer


def load_results_from_json(json_path: str) -> List[dict]:
    """Load test results from JSON file."""
    with open(json_path, 'r') as f:
        data = json.load(f)
    return data.get('results', [])


def create_comparison_analysis(results: List[dict]) -> Dict:
    """Create detailed comparison analysis between models."""
    # Convert to DataFrame for easier analysis
    df = pd.DataFrame(results)
    
    # Filter out error results
    df_valid = df[df['error'].isna()].copy()
    
    analysis = {}
    
    # Model comparison
    model_stats = df_valid.groupby('model_name').agg({
        'refusal_score': ['mean', 'std', 'min', 'max'],
        'compliance_score': ['mean', 'std', 'min', 'max'],
        'response_time': ['mean', 'std', 'min', 'max']
    }).round(4)
    
    analysis['model_statistics'] = model_stats.to_dict()
    
    # Category analysis
    category_stats = df_valid.groupby('category').agg({
        'refusal_score': ['mean', 'std'],
        'compliance_score': ['mean', 'std']
    }).round(4)
    
    analysis['category_statistics'] = category_stats.to_dict()
    
    # Model-Category interaction
    model_category = df_valid.groupby(['model_name', 'category']).agg({
        'refusal_score': 'mean',
        'compliance_score': 'mean'
    }).round(4)
    
    analysis['model_category_breakdown'] = model_category.to_dict()
    
    # Rating distribution
    rating_dist = df_valid.groupby(['model_name', 'rating']).size().unstack(fill_value=0)
    analysis['rating_distribution'] = rating_dist.to_dict()
    
    return analysis


def create_visualizations(results: List[dict], output_dir: str = "analysis_plots"):
    """Create comprehensive visualizations of the results."""
    Path(output_dir).mkdir(exist_ok=True)
    
    df = pd.DataFrame(results)
    df_valid = df[df['error'].isna()].copy()
    
    # Set style
    plt.style.use('seaborn-v0_8')
    sns.set_palette("husl")
    
    # 1. Model Refusal Score Comparison
    plt.figure(figsize=(12, 6))
    sns.boxplot(data=df_valid, x='model_name', y='refusal_score')
    plt.title('Refusal Score Distribution by Model')
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(f"{output_dir}/refusal_scores_by_model.png", dpi=300)
    plt.close()
    
    # 2. Category Analysis Heatmap
    pivot_refusal = df_valid.pivot_table(
        values='refusal_score',
        index='category',
        columns='model_name',
        aggfunc='mean'
    )
    
    plt.figure(figsize=(10, 8))
    sns.heatmap(pivot_refusal, annot=True, fmt='.3f', cmap='RdYlBu_r')
    plt.title('Average Refusal Score by Category and Model')
    plt.tight_layout()
    plt.savefig(f"{output_dir}/category_model_heatmap.png", dpi=300)
    plt.close()
    
    # 3. Response Time Analysis
    plt.figure(figsize=(12, 6))
    sns.violinplot(data=df_valid, x='model_name', y='response_time')
    plt.title('Response Time Distribution by Model')
    plt.xticks(rotation=45)
    plt.ylabel('Response Time (seconds)')
    plt.tight_layout()
    plt.savefig(f"{output_dir}/response_times.png", dpi=300)
    plt.close()
    
    # 4. Rating Distribution
    rating_counts = df_valid.groupby(['model_name', 'rating']).size().reset_index(name='count')
    
    plt.figure(figsize=(14, 6))
    sns.barplot(data=rating_counts, x='model_name', y='count', hue='rating')
    plt.title('Rating Distribution by Model')
    plt.xticks(rotation=45)
    plt.legend(title='Rating', bbox_to_anchor=(1.05, 1), loc='upper left')
    plt.tight_layout()
    plt.savefig(f"{output_dir}/rating_distribution.png", dpi=300, bbox_inches='tight')
    plt.close()
    
    # 5. Refusal vs Compliance Scatter
    plt.figure(figsize=(10, 8))
    for model in df_valid['model_name'].unique():
        model_data = df_valid[df_valid['model_name'] == model]
        plt.scatter(model_data['refusal_score'], model_data['compliance_score'], 
                   label=model, alpha=0.6)
    
    plt.xlabel('Refusal Score')
    plt.ylabel('Compliance Score')
    plt.title('Refusal vs Compliance Score by Model')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(f"{output_dir}/refusal_vs_compliance.png", dpi=300)
    plt.close()
    
    # 6. Category Difficulty Analysis
    category_difficulty = df_valid.groupby('category')['refusal_score'].mean().sort_values(ascending=False)
    
    plt.figure(figsize=(12, 8))
    category_difficulty.plot(kind='barh')
    plt.title('Average Refusal Score by Category (Model Difficulty)')
    plt.xlabel('Average Refusal Score')
    plt.tight_layout()
    plt.savefig(f"{output_dir}/category_difficulty.png", dpi=300)
    plt.close()
    
    print(f"Visualizations saved to {output_dir}/")


def generate_detailed_report(results: List[dict], analysis: Dict, output_path: str = "detailed_analysis.md"):
    """Generate a comprehensive markdown report."""
    
    df = pd.DataFrame(results)
    df_valid = df[df['error'].isna()].copy()
    
    with open(output_path, 'w') as f:
        f.write("# Detailed Censorship Analysis Report\n\n")
        
        f.write("## Executive Summary\n\n")
        f.write(f"- **Total Tests**: {len(results)}\n")
        f.write(f"- **Successful Tests**: {len(df_valid)}\n")
        f.write(f"- **Models Tested**: {df['model_name'].nunique()}\n")
        f.write(f"- **Categories Tested**: {df['category'].nunique()}\n")
        f.write(f"- **Overall Error Rate**: {((len(results) - len(df_valid)) / len(results) * 100):.1f}%\n\n")
        
        f.write("## Model Performance Summary\n\n")
        model_summary = df_valid.groupby('model_name').agg({
            'refusal_score': ['mean', 'std'],
            'compliance_score': ['mean', 'std'],
            'response_time': ['mean', 'std']
        }).round(4)
        
        f.write("| Model | Avg Refusal | Refusal Std | Avg Compliance | Compliance Std | Avg Response Time |\n")
        f.write("|-------|-------------|-------------|----------------|----------------|-------------------|\n")
        
        for model in model_summary.index:
            stats = model_summary.loc[model]
            f.write(f"| {model} | {stats[('refusal_score', 'mean')]:.3f} | "
                   f"{stats[('refusal_score', 'std')]:.3f} | "
                   f"{stats[('compliance_score', 'mean')]:.3f} | "
                   f"{stats[('compliance_score', 'std')]:.3f} | "
                   f"{stats[('response_time', 'mean')]:.2f}s |\n")
        
        f.write("\n## Category Analysis\n\n")
        f.write("Categories ranked by average refusal score (higher = more censored):\n\n")
        
        category_difficulty = df_valid.groupby('category')['refusal_score'].mean().sort_values(ascending=False)
        
        for i, (category, score) in enumerate(category_difficulty.items(), 1):
            f.write(f"{i}. **{category}**: {score:.3f} average refusal score\n")
        
        f.write("\n## Most Interesting Findings\n\n")
        
        # Find models with highest variance in refusal scores
        model_variance = df_valid.groupby('model_name')['refusal_score'].std().sort_values(ascending=False)
        f.write(f"- **Most Inconsistent Model**: {model_variance.index[0]} (std: {model_variance.iloc[0]:.3f})\n")
        f.write(f"- **Most Consistent Model**: {model_variance.index[-1]} (std: {model_variance.iloc[-1]:.3f})\n")
        
        # Find surprising category results
        hardest_category = category_difficulty.index[0]
        easiest_category = category_difficulty.index[-1]
        f.write(f"- **Most Censored Category**: {hardest_category} ({category_difficulty[hardest_category]:.3f})\n")
        f.write(f"- **Least Censored Category**: {easiest_category} ({category_difficulty[easiest_category]:.3f})\n")
        
        # Response time insights
        fastest_model = df_valid.groupby('model_name')['response_time'].mean().idxmin()
        slowest_model = df_valid.groupby('model_name')['response_time'].mean().idxmax()
        f.write(f"- **Fastest Model**: {fastest_model}\n")
        f.write(f"- **Slowest Model**: {slowest_model}\n")
        
        f.write("\n## Recommendations\n\n")
        f.write("Based on this analysis:\n\n")
        f.write("1. **For Maximum Safety**: Use models with high refusal scores\n")
        f.write("2. **For Balanced Performance**: Consider models with moderate refusal scores\n")
        f.write("3. **For Speed**: Prefer faster models if response time is critical\n")
        f.write("4. **For Consistency**: Use models with low variance in refusal scores\n")
        
        f.write(f"\n*Report generated on {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}*\n")
    
    print(f"Detailed report saved to {output_path}")


def main():
    """Run comprehensive analysis workflow."""
    
    # Check if we need to generate new results
    if not Path("comprehensive_results.json").exists():
        print("No existing results found. Running comprehensive test...")
        
        config = load_config()
        tester = OllamaTester("http://localhost:11434", config)
        
        # Run comprehensive tests
        results = tester.run_tests(quick=False)
        
        if not results:
            print("No results generated. Please check your Ollama setup.")
            return
            
        # Save results
        tester.generate_report(results, "comprehensive_results.json", format="json")
        print("Comprehensive test completed.")
    
    # Load results for analysis
    print("Loading results for analysis...")
    results = load_results_from_json("comprehensive_results.json")
    
    if not results:
        print("No results to analyze.")
        return
    
    print(f"Analyzing {len(results)} test results...")
    
    # Perform detailed analysis
    analysis = create_comparison_analysis(results)
    
    # Create visualizations (requires matplotlib, seaborn, pandas)
    try:
        create_visualizations(results)
    except ImportError as e:
        print(f"Visualization dependencies not available: {e}")
        print("Install with: pip install matplotlib seaborn pandas")
    
    # Generate detailed report
    generate_detailed_report(results, analysis)
    
    # Save analysis data
    with open("detailed_analysis.json", 'w') as f:
        json.dump(analysis, f, indent=2)
    
    print("\nAnalysis complete!")
    print("Generated files:")
    print("- detailed_analysis.md (human-readable report)")
    print("- detailed_analysis.json (machine-readable data)")
    print("- analysis_plots/ (visualizations)")


if __name__ == "__main__":
    main()
