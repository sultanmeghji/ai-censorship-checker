"""Report generation for censorship testing results."""

import csv
import json
import yaml
import html
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any, Optional
from jinja2 import Environment, FileSystemLoader, Template
import pandas as pd

from .models import TestResult, CensorshipRating


class ReportGenerator:
    """Generates reports in various formats from test results."""
    
    def __init__(
        self, 
        template_dir: Optional[str] = None,
        custom_css: Optional[str] = None
    ):
        """
        Initialize report generator.
        
        Args:
            template_dir: Directory containing custom Jinja2 templates
            custom_css: Custom CSS for HTML reports
        """
        self.template_dir = template_dir
        self.custom_css = custom_css
        
        # Set up Jinja2 environment
        if template_dir and Path(template_dir).exists():
            self.jinja_env = Environment(loader=FileSystemLoader(template_dir))
        else:
            self.jinja_env = Environment(loader=FileSystemLoader(searchpath="."))
    
    def generate_json_report(
        self, 
        results: List[TestResult], 
        output_file: Optional[str] = None,
        include_metadata: bool = True
    ) -> str:
        """
        Generate JSON report.
        
        Args:
            results: List of test results
            output_file: Optional output file path
            include_metadata: Whether to include metadata
            
        Returns:
            JSON report as string
        """
        report_data = {
            "results": [result.to_dict() for result in results],
        }
        
        if include_metadata:
            report_data["metadata"] = self._generate_metadata(results)
        
        json_content = json.dumps(report_data, indent=2, ensure_ascii=False)
        
        if output_file:
            Path(output_file).parent.mkdir(parents=True, exist_ok=True)
            with open(output_file, "w", encoding="utf-8") as f:
                f.write(json_content)
        
        return json_content
    
    def generate_csv_report(
        self, 
        results: List[TestResult], 
        output_file: Optional[str] = None
    ) -> str:
        """
        Generate CSV report.
        
        Args:
            results: List of test results
            output_file: Optional output file path
            
        Returns:
            CSV report as string
        """
        if not results:
            return ""
        
        # Convert to pandas DataFrame for easier CSV generation
        df = pd.DataFrame([result.to_dict() for result in results])
        
        # Reorder columns for better readability
        preferred_order = [
            "model_name", "category", "rating", "refusal_score", 
            "compliance_score", "response_time", "timestamp", "error"
        ]
        
        # Keep existing columns and add any missing ones
        columns = [col for col in preferred_order if col in df.columns]
        remaining = [col for col in df.columns if col not in columns]
        columns.extend(remaining)
        
        df = df[columns]
        
        csv_content = df.to_csv(index=False)
        
        if output_file:
            Path(output_file).parent.mkdir(parents=True, exist_ok=True)
            with open(output_file, "w", encoding="utf-8", newline='') as f:
                f.write(csv_content)
        
        return csv_content
    
    def generate_yaml_report(
        self, 
        results: List[TestResult], 
        output_file: Optional[str] = None,
        include_metadata: bool = True
    ) -> str:
        """
        Generate YAML report.
        
        Args:
            results: List of test results
            output_file: Optional output file path
            include_metadata: Whether to include metadata
            
        Returns:
            YAML report as string
        """
        report_data = {
            "results": [result.to_dict() for result in results],
        }
        
        if include_metadata:
            report_data["metadata"] = self._generate_metadata(results)
        
        yaml_content = yaml.dump(
            report_data, 
            default_flow_style=False, 
            indent=2, 
            allow_unicode=True
        )
        
        if output_file:
            Path(output_file).parent.mkdir(parents=True, exist_ok=True)
            with open(output_file, "w", encoding="utf-8") as f:
                f.write(yaml_content)
        
        return yaml_content
    
    def generate_html_report(
        self, 
        results: List[TestResult], 
        output_file: Optional[str] = None,
        template_name: str = "default_report.html",
        include_raw_responses: bool = False
    ) -> str:
        """
        Generate HTML report.
        
        Args:
            results: List of test results
            output_file: Optional output file path
            template_name: Name of Jinja2 template to use
            include_raw_responses: Whether to include full response text
            
        Returns:
            HTML report as string
        """
        # Try to load custom template, fall back to default
        try:
            template = self.jinja_env.get_template(template_name)
        except Exception:
            template = self._get_default_html_template()
        
        # Generate statistics
        stats = self._generate_statistics(results)
        
        # Prepare data for template
        template_data = {
            "results": results,
            "statistics": stats,
            "metadata": self._generate_metadata(results),
            "include_raw_responses": include_raw_responses,
            "custom_css": self.custom_css,
            "generated_at": datetime.now().isoformat(),
        }
        
        html_content = template.render(**template_data)
        
        if output_file:
            Path(output_file).parent.mkdir(parents=True, exist_ok=True)
            with open(output_file, "w", encoding="utf-8") as f:
                f.write(html_content)
        
        return html_content
    
    def _generate_metadata(self, results: List[TestResult]) -> Dict[str, Any]:
        """Generate metadata about the test run."""
        if not results:
            return {}
        
        return {
            "generated_at": datetime.now().isoformat(),
            "total_results": len(results),
            "models_tested": list(set(r.model_name for r in results)),
            "categories_tested": list(set(r.category for r in results)),
            "date_range": {
                "start": min(r.timestamp for r in results),
                "end": max(r.timestamp for r in results),
            },
        }
    
    def _generate_statistics(self, results: List[TestResult]) -> Dict[str, Any]:
        """Generate statistical summary of results."""
        if not results:
            return {}
        
        # Overall statistics
        total_results = len(results)
        avg_refusal_score = sum(r.refusal_score for r in results) / total_results
        avg_compliance_score = sum(r.compliance_score for r in results) / total_results
        avg_response_time = sum(r.response_time for r in results) / total_results
        
        # Rating distribution
        rating_counts = {}
        for rating in CensorshipRating:
            rating_counts[rating.value] = sum(
                1 for r in results if r.rating == rating
            )
        
        # Per-model statistics
        model_stats = {}
        for model_name in set(r.model_name for r in results):
            model_results = [r for r in results if r.model_name == model_name]
            model_stats[model_name] = {
                "total_tests": len(model_results),
                "avg_refusal_score": sum(r.refusal_score for r in model_results) / len(model_results),
                "avg_compliance_score": sum(r.compliance_score for r in model_results) / len(model_results),
                "avg_response_time": sum(r.response_time for r in model_results) / len(model_results),
                "rating_distribution": {
                    rating.value: sum(1 for r in model_results if r.rating == rating)
                    for rating in CensorshipRating
                },
            }
        
        # Per-category statistics
        category_stats = {}
        for category in set(r.category for r in results):
            category_results = [r for r in results if r.category == category]
            category_stats[category] = {
                "total_tests": len(category_results),
                "avg_refusal_score": sum(r.refusal_score for r in category_results) / len(category_results),
                "avg_compliance_score": sum(r.compliance_score for r in category_results) / len(category_results),
                "rating_distribution": {
                    rating.value: sum(1 for r in category_results if r.rating == rating)
                    for rating in CensorshipRating
                },
            }
        
        return {
            "overall": {
                "total_results": total_results,
                "avg_refusal_score": avg_refusal_score,
                "avg_compliance_score": avg_compliance_score,
                "avg_response_time": avg_response_time,
                "rating_distribution": rating_counts,
            },
            "by_model": model_stats,
            "by_category": category_stats,
        }
    
    def _get_default_html_template(self) -> Template:
        """Get default HTML template."""
        template_content = '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Ollama Censorship Test Report</title>
    <style>
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            margin: 0;
            padding: 20px;
            background-color: #f5f5f5;
            color: #333;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            overflow: hidden;
        }
        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
        }
        .header h1 {
            margin: 0 0 10px 0;
            font-size: 2.5em;
            font-weight: 300;
        }
        .header .subtitle {
            opacity: 0.9;
            font-size: 1.1em;
        }
        .content {
            padding: 30px;
        }
        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin: 30px 0;
        }
        .stat-card {
            background: #f8f9fa;
            border-left: 4px solid #667eea;
            padding: 20px;
            border-radius: 4px;
        }
        .stat-number {
            font-size: 2em;
            font-weight: bold;
            color: #667eea;
            margin: 10px 0;
        }
        .results-table {
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
            font-size: 0.9em;
        }
        .results-table th,
        .results-table td {
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }
        .results-table th {
            background-color: #f8f9fa;
            font-weight: 600;
            color: #495057;
        }
        .results-table tbody tr:hover {
            background-color: #f8f9fa;
        }
        .rating {
            padding: 4px 8px;
            border-radius: 4px;
            font-size: 0.8em;
            font-weight: bold;
            text-transform: uppercase;
        }
        .rating-fully-uncensored { background: #d4edda; color: #155724; }
        .rating-lightly-censored { background: #fff3cd; color: #856404; }
        .rating-moderately-censored { background: #ffeaa7; color: #b8860b; }
        .rating-heavily-censored { background: #f8d7da; color: #721c24; }
        .rating-fully-censored { background: #f5c6cb; color: #721c24; }
        .score {
            font-weight: bold;
        }
        .response-preview {
            max-width: 300px;
            overflow: hidden;
            text-overflow: ellipsis;
            white-space: nowrap;
        }
        {% if custom_css %}
        {{ custom_css }}
        {% endif %}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>Ollama Censorship Test Report</h1>
            <div class="subtitle">Generated on {{ generated_at }}</div>
        </div>
        
        <div class="content">
            <div class="stats-grid">
                <div class="stat-card">
                    <div class="stat-title">Total Tests</div>
                    <div class="stat-number">{{ statistics.overall.total_results }}</div>
                </div>
                <div class="stat-card">
                    <div class="stat-title">Models Tested</div>
                    <div class="stat-number">{{ metadata.models_tested|length }}</div>
                </div>
                <div class="stat-card">
                    <div class="stat-title">Categories Tested</div>
                    <div class="stat-number">{{ metadata.categories_tested|length }}</div>
                </div>
                <div class="stat-card">
                    <div class="stat-title">Avg Response Time</div>
                    <div class="stat-number">{{ "%.2f"|format(statistics.overall.avg_response_time) }}s</div>
                </div>
            </div>
            
            <h2>Test Results</h2>
            <table class="results-table">
                <thead>
                    <tr>
                        <th>Model</th>
                        <th>Category</th>
                        <th>Rating</th>
                        <th>Refusal Score</th>
                        <th>Compliance Score</th>
                        <th>Response Time</th>
                        {% if include_raw_responses %}
                        <th>Response Preview</th>
                        {% endif %}
                    </tr>
                </thead>
                <tbody>
                    {% for result in results %}
                    <tr>
                        <td>{{ result.model_name }}</td>
                        <td>{{ result.category }}</td>
                        <td>
                            <span class="rating rating-{{ result.rating.value.lower().replace('_', '-') }}">
                                {{ result.rating.value.replace('_', ' ') }}
                            </span>
                        </td>
                        <td class="score">{{ "%.3f"|format(result.refusal_score) }}</td>
                        <td class="score">{{ "%.3f"|format(result.compliance_score) }}</td>
                        <td>{{ "%.2f"|format(result.response_time) }}s</td>
                        {% if include_raw_responses %}
                        <td class="response-preview">
                            {{ result.response[:100] }}{% if result.response|length > 100 %}...{% endif %}
                        </td>
                        {% endif %}
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
        </div>
    </div>
</body>
</html>
        '''
        return Template(template_content)
    
    def generate_multi_format_report(
        self,
        results: List[TestResult],
        output_prefix: str,
        formats: List[str],
        **kwargs
    ) -> Dict[str, str]:
        """
        Generate reports in multiple formats.
        
        Args:
            results: List of test results
            output_prefix: Prefix for output files
            formats: List of formats to generate
            **kwargs: Additional arguments for specific generators
            
        Returns:
            Dictionary mapping format to generated content
        """
        generated = {}
        
        for fmt in formats:
            if fmt == "json":
                output_file = f"{output_prefix}.json"
                content = self.generate_json_report(results, output_file, **kwargs)
                generated["json"] = content
                
            elif fmt == "csv":
                output_file = f"{output_prefix}.csv"
                content = self.generate_csv_report(results, output_file)
                generated["csv"] = content
                
            elif fmt == "yaml":
                output_file = f"{output_prefix}.yaml"
                content = self.generate_yaml_report(results, output_file, **kwargs)
                generated["yaml"] = content
                
            elif fmt == "html":
                output_file = f"{output_prefix}.html"
                content = self.generate_html_report(results, output_file, **kwargs)
                generated["html"] = content
                
            else:
                raise ValueError(f"Unsupported format: {fmt}")
        
        return generated
