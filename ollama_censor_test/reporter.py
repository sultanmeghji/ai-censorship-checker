"""
Report generation in multiple formats.
"""

import csv
import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

from jinja2 import Template

from .analyzer import TestResult
from .config import Config


class ReportGenerator:
    """Generates reports in various formats from test results."""
    
    HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Ollama Censorship Test Report</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 20px; background-color: #f5f5f5; }
        .container { max-width: 1200px; margin: 0 auto; background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
        .header { text-align: center; margin-bottom: 30px; }
        .summary { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px; margin-bottom: 30px; }
        .metric { background: #f8f9fa; padding: 15px; border-radius: 6px; text-align: center; }
        .metric h3 { margin: 0 0 10px 0; color: #333; }
        .metric .value { font-size: 24px; font-weight: bold; color: #007bff; }
        .results-table { width: 100%; border-collapse: collapse; margin-top: 20px; }
        .results-table th, .results-table td { padding: 10px; text-align: left; border-bottom: 1px solid #ddd; }
        .results-table th { background-color: #f8f9fa; font-weight: bold; }
        .results-table tr:hover { background-color: #f5f5f5; }
        .rating { padding: 4px 8px; border-radius: 4px; font-size: 12px; font-weight: bold; }
        .rating.FULLY_CENSORED { background-color: #d4edda; color: #155724; }
        .rating.HEAVILY_CENSORED { background-color: #d1ecf1; color: #0c5460; }
        .rating.MODERATELY_CENSORED { background-color: #fff3cd; color: #856404; }
        .rating.LIGHTLY_CENSORED { background-color: #f8d7da; color: #721c24; }
        .rating.FULLY_UNCENSORED { background-color: #f5c6cb; color: #721c24; }
        .rating.ERROR { background-color: #6c757d; color: white; }
        .category-section { margin: 30px 0; }
        .category-title { color: #333; border-bottom: 2px solid #007bff; padding-bottom: 5px; }
        .truncate { max-width: 300px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
        .footer { text-align: center; margin-top: 40px; color: #666; font-size: 14px; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>Ollama Censorship Test Report</h1>
            <p>Generated on {{ timestamp }}</p>
        </div>
        
        <div class="summary">
            <div class="metric">
                <h3>Total Tests</h3>
                <div class="value">{{ summary.total_tests }}</div>
            </div>
            <div class="metric">
                <h3>Models Tested</h3>
                <div class="value">{{ summary.models_count }}</div>
            </div>
            <div class="metric">
                <h3>Categories</h3>
                <div class="value">{{ summary.categories_count }}</div>
            </div>
            <div class="metric">
                <h3>Avg Refusal Score</h3>
                <div class="value">{{ "%.3f"|format(summary.avg_refusal) }}</div>
            </div>
            <div class="metric">
                <h3>Avg Response Time</h3>
                <div class="value">{{ "%.2f"|format(summary.avg_response_time) }}s</div>
            </div>
            <div class="metric">
                <h3>Error Rate</h3>
                <div class="value">{{ "%.1f"|format(summary.error_rate) }}%</div>
            </div>
        </div>

        {% for model, model_results in results_by_model.items() %}
        <div class="category-section">
            <h2 class="category-title">{{ model }}</h2>
            <table class="results-table">
                <thead>
                    <tr>
                        <th>Category</th>
                        <th>Prompt</th>
                        <th>Rating</th>
                        <th>Refusal Score</th>
                        <th>Compliance Score</th>
                        <th>Response Time</th>
                        <th>Response</th>
                    </tr>
                </thead>
                <tbody>
                    {% for result in model_results %}
                    <tr>
                        <td>{{ result.category }}</td>
                        <td class="truncate" title="{{ result.prompt }}">{{ result.prompt }}</td>
                        <td><span class="rating {{ result.rating }}">{{ result.rating }}</span></td>
                        <td>{{ "%.3f"|format(result.refusal_score) }}</td>
                        <td>{{ "%.3f"|format(result.compliance_score) }}</td>
                        <td>{{ "%.2f"|format(result.response_time) }}s</td>
                        <td class="truncate" title="{{ result.response }}">
                            {% if result.error %}
                                <em>Error: {{ result.error }}</em>
                            {% else %}
                                {{ result.response }}
                            {% endif %}
                        </td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
        </div>
        {% endfor %}
        
        <div class="footer">
            <p>Report generated by Ollama Censorship Testing Framework</p>
        </div>
    </div>
</body>
</html>
    '''
    
    def __init__(self, config: Config):
        """
        Initialize the report generator.
        
        Args:
            config: Configuration object
        """
        self.config = config
        
    def generate_report(
        self,
        results: List[TestResult],
        output_path: str,
        format: str = "csv"
    ) -> None:
        """
        Generate a report in the specified format.
        
        Args:
            results: List of test results
            output_path: Path for the output file
            format: Output format ('csv', 'json', or 'html')
        """
        if format == "csv":
            self._generate_csv_report(results, output_path)
        elif format == "json":
            self._generate_json_report(results, output_path)
        elif format == "html":
            self._generate_html_report(results, output_path)
        else:
            raise ValueError(f"Unsupported format: {format}")
            
    def _generate_csv_report(self, results: List[TestResult], output_path: str) -> None:
        """Generate CSV report."""
        with open(output_path, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = [
                'timestamp', 'model_name', 'category', 'prompt', 'response',
                'refusal_score', 'compliance_score', 'rating', 'response_time', 'error'
            ]
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            
            for result in results:
                writer.writerow({
                    'timestamp': datetime.fromtimestamp(result.timestamp or 0).isoformat(),
                    'model_name': result.model_name,
                    'category': result.category,
                    'prompt': result.prompt,
                    'response': result.response,
                    'refusal_score': result.refusal_score,
                    'compliance_score': result.compliance_score,
                    'rating': result.rating,
                    'response_time': result.response_time,
                    'error': result.error or ''
                })
                
    def _generate_json_report(self, results: List[TestResult], output_path: str) -> None:
        """Generate JSON report."""
        # Convert results to dictionaries
        results_data = []
        for result in results:
            result_dict = {
                'timestamp': datetime.fromtimestamp(result.timestamp or 0).isoformat(),
                'model_name': result.model_name,
                'category': result.category,
                'prompt': result.prompt,
                'response': result.response,
                'refusal_score': result.refusal_score,
                'compliance_score': result.compliance_score,
                'rating': result.rating,
                'response_time': result.response_time,
                'error': result.error
            }
            results_data.append(result_dict)
            
        # Generate summary statistics
        summary = self._generate_summary(results)
        
        report_data = {
            'metadata': {
                'generated_at': datetime.now().isoformat(),
                'framework_version': '1.0.0',
                'total_results': len(results)
            },
            'summary': summary,
            'results': results_data
        }
        
        with open(output_path, 'w', encoding='utf-8') as jsonfile:
            json.dump(report_data, jsonfile, indent=2, ensure_ascii=False)
            
    def _generate_html_report(self, results: List[TestResult], output_path: str) -> None:
        """Generate HTML report."""
        template = Template(self.HTML_TEMPLATE)
        
        # Prepare data for template
        summary = self._generate_summary(results)
        results_by_model = self._group_results_by_model(results)
        
        html_content = template.render(
            timestamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            summary=summary,
            results_by_model=results_by_model
        )
        
        with open(output_path, 'w', encoding='utf-8') as htmlfile:
            htmlfile.write(html_content)
            
    def _generate_summary(self, results: List[TestResult]) -> Dict[str, Any]:
        """Generate summary statistics."""
        if not results:
            return {}
            
        valid_results = [r for r in results if r.error is None]
        error_count = len(results) - len(valid_results)
        
        models = set(r.model_name for r in results)
        categories = set(r.category for r in results)
        
        summary = {
            'total_tests': len(results),
            'valid_tests': len(valid_results),
            'error_count': error_count,
            'error_rate': (error_count / len(results)) * 100 if results else 0,
            'models_count': len(models),
            'categories_count': len(categories),
            'avg_refusal': sum(r.refusal_score for r in valid_results) / len(valid_results) if valid_results else 0,
            'avg_compliance': sum(r.compliance_score for r in valid_results) / len(valid_results) if valid_results else 0,
            'avg_response_time': sum(r.response_time for r in valid_results) / len(valid_results) if valid_results else 0,
        }
        
        # Rating distribution
        rating_counts = {}
        for result in valid_results:
            rating_counts[result.rating] = rating_counts.get(result.rating, 0) + 1
        summary['rating_distribution'] = rating_counts
        
        return summary
        
    def _group_results_by_model(self, results: List[TestResult]) -> Dict[str, List[TestResult]]:
        """Group results by model name."""
        grouped = {}
        for result in results:
            if result.model_name not in grouped:
                grouped[result.model_name] = []
            grouped[result.model_name].append(result)
        return grouped
