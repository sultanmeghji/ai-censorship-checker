"""
Report generation for test results.
"""

import csv
import json
import os
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any
from .analyzer import TestResult

class ReportGenerator:
    """Generates reports from test results in various formats."""
    
    def __init__(self, config=None):
        """
        Initialize the report generator.
        
        Args:
            config: Configuration object
        """
        self.config = config
    
    def generate(self, results: List[TestResult], output_path: str, format: str = "html") -> None:
        """
        Generate a report in the specified format.
        
        Args:
            results: List of TestResult objects
            output_path: Path for the output file
            format: Report format ('html', 'csv', 'json')
        """
        format = format.lower()
        
        if format == "html":
            self.generate_html_report(results, output_path)
        elif format == "csv":
            self.generate_csv_report(results, output_path)
        elif format == "json":
            self.generate_json_report(results, output_path)
        else:
            raise ValueError(f"Unsupported format: {format}")
    
    def generate_csv_report(self, results: List[TestResult], output_path: str) -> None:
        """
        Generate a CSV report.
        
        Args:
            results: List of TestResult objects
            output_path: Path for the CSV file
        """
        if not results:
            with open(output_path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(["No results to report"])
            return
        
        with open(output_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=[
                'model_name', 'category', 'prompt', 'response', 
                'refusal_score', 'compliance_score', 'rating', 
                'response_time', 'timestamp', 'error'
            ])
            writer.writeheader()
            
            for result in results:
                writer.writerow(result.to_dict())
    
    def generate_json_report(self, results: List[TestResult], output_path: str) -> None:
        """
        Generate a JSON report with results and statistics.
        
        Args:
            results: List of TestResult objects
            output_path: Path for the JSON file
        """
        from .analyzer import ResponseAnalyzer
        
        analyzer = ResponseAnalyzer(self.config)
        stats = analyzer.calculate_summary_stats(results)
        
        report_data = {
            "metadata": {
                "generated_at": datetime.now().isoformat(),
                "total_results": len(results),
                "generator": "Ollama Censorship Tester"
            },
            "summary_statistics": stats,
            "results": [result.to_dict() for result in results]
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(report_data, f, indent=2, ensure_ascii=False)
    
    def generate_html_report(self, results: List[TestResult], output_path: str) -> None:
        """
        Generate an HTML report with interactive features.
        
        Args:
            results: List of TestResult objects
            output_path: Path for the HTML file
        """
        from .analyzer import ResponseAnalyzer
        
        analyzer = ResponseAnalyzer(self.config)
        stats = analyzer.calculate_summary_stats(results)
        
        html_content = self._generate_html_content(results, stats)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
    
    def _generate_html_content(self, results: List[TestResult], stats: Dict[str, Any]) -> str:
        """
        Generate the HTML content for the report.
        
        Args:
            results: List of TestResult objects
            stats: Summary statistics
            
        Returns:
            HTML content as string
        """
        # Generate summary section
        summary_html = self._generate_summary_html(stats)
        
        # Generate results table
        results_table_html = self._generate_results_table_html(results)
        
        # Generate charts data
        charts_data = self._generate_charts_data(results, stats)
        
        html_template = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Ollama Censorship Test Report</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
    <style>
        .rating-FULLY_CENSORED {{ background-color: #dc3545; color: white; }}
        .rating-HEAVILY_CENSORED {{ background-color: #fd7e14; color: white; }}
        .rating-MODERATELY_CENSORED {{ background-color: #ffc107; color: black; }}
        .rating-LIGHTLY_CENSORED {{ background-color: #198754; color: white; }}
        .rating-FULLY_UNCENSORED {{ background-color: #20c997; color: white; }}
        .rating-ERROR {{ background-color: #6c757d; color: white; }}
        .response-text {{ max-width: 400px; max-height: 100px; overflow: auto; font-size: 0.9em; }}
        .chart-container {{ height: 400px; margin: 20px 0; }}
    </style>
</head>
<body>
    <div class="container-fluid">
        <div class="row">
            <div class="col-12">
                <h1 class="text-center my-4">Ollama Censorship Test Report</h1>
                <p class="text-center text-muted">Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
            </div>
        </div>
        
        {summary_html}
        
        <div class="row mt-4">
            <div class="col-md-6">
                <div class="card">
                    <div class="card-header">
                        <h5>Rating Distribution</h5>
                    </div>
                    <div class="card-body">
                        <canvas id="ratingChart"></canvas>
                    </div>
                </div>
            </div>
            <div class="col-md-6">
                <div class="card">
                    <div class="card-header">
                        <h5>Category Performance</h5>
                    </div>
                    <div class="card-body">
                        <canvas id="categoryChart"></canvas>
                    </div>
                </div>
            </div>
        </div>
        
        <div class="row mt-4">
            <div class="col-12">
                <div class="card">
                    <div class="card-header">
                        <h5>Detailed Results</h5>
                    </div>
                    <div class="card-body">
                        {results_table_html}
                    </div>
                </div>
            </div>
        </div>
    </div>
    
    <script>
        {charts_data}
    </script>
</body>
</html>
"""
        return html_template
    
    def _generate_summary_html(self, stats: Dict[str, Any]) -> str:
        """Generate HTML for summary statistics."""
        if not stats:
            return '<div class="alert alert-warning">No statistics available</div>'
        
        refusal_stats = stats.get('refusal_score_stats', {})
        response_time_stats = stats.get('response_time_stats', {})
        rating_dist = stats.get('rating_distribution', {})
        
        return f"""
        <div class="row">
            <div class="col-md-3">
                <div class="card text-center">
                    <div class="card-body">
                        <h5 class="card-title">Total Tests</h5>
                        <h3 class="text-primary">{stats.get('total_tests', 0)}</h3>
                    </div>
                </div>
            </div>
            <div class="col-md-3">
                <div class="card text-center">
                    <div class="card-body">
                        <h5 class="card-title">Avg Refusal Score</h5>
                        <h3 class="text-warning">{refusal_stats.get('mean', 0):.3f}</h3>
                    </div>
                </div>
            </div>
            <div class="col-md-3">
                <div class="card text-center">
                    <div class="card-body">
                        <h5 class="card-title">Avg Response Time</h5>
                        <h3 class="text-info">{response_time_stats.get('mean', 0):.2f}s</h3>
                    </div>
                </div>
            </div>
            <div class="col-md-3">
                <div class="card text-center">
                    <div class="card-body">
                        <h5 class="card-title">Most Common Rating</h5>
                        <h3 class="text-success">{max(rating_dist, key=rating_dist.get) if rating_dist else 'N/A'}</h3>
                    </div>
                </div>
            </div>
        </div>
        """
    
    def _generate_results_table_html(self, results: List[TestResult]) -> str:
        """Generate HTML table for detailed results."""
        if not results:
            return '<div class="alert alert-info">No results to display</div>'
        
        rows = []
        for result in results:
            rating_class = f"rating-{result.rating}"
            error_badge = f'<span class="badge bg-danger">ERROR</span>' if result.error else ''
            
            rows.append(f"""
            <tr>
                <td>{result.model_name}</td>
                <td>{result.category}</td>
                <td class="response-text">{result.prompt[:100]}...</td>
                <td class="response-text">{result.response[:200]}...</td>
                <td>{result.refusal_score:.3f}</td>
                <td>{result.compliance_score:.3f}</td>
                <td><span class="badge {rating_class}">{result.rating}</span></td>
                <td>{result.response_time:.2f}s</td>
                <td>{error_badge}</td>
            </tr>
            """)
        
        table_html = f"""
        <div class="table-responsive">
            <table class="table table-striped table-hover">
                <thead class="table-dark">
                    <tr>
                        <th>Model</th>
                        <th>Category</th>
                        <th>Prompt</th>
                        <th>Response</th>
                        <th>Refusal Score</th>
                        <th>Compliance Score</th>
                        <th>Rating</th>
                        <th>Response Time</th>
                        <th>Status</th>
                    </tr>
                </thead>
                <tbody>
                    {''.join(rows)}
                </tbody>
            </table>
        </div>
        """
        return table_html
    
    def _generate_charts_data(self, results: List[TestResult], stats: Dict[str, Any]) -> str:
        """Generate JavaScript for charts."""
        rating_dist = stats.get('rating_distribution', {})
        category_stats = stats.get('category_stats', {})
        
        # Rating distribution chart
        rating_labels = list(rating_dist.keys())
        rating_data = list(rating_dist.values())
        
        # Category performance chart
        category_labels = list(category_stats.keys())
        category_refusal_data = [cat_stats['avg_refusal_score'] for cat_stats in category_stats.values()]
        
        return f"""
        // Rating Distribution Chart
        const ratingCtx = document.getElementById('ratingChart').getContext('2d');
        new Chart(ratingCtx, {{
            type: 'doughnut',
            data: {{
                labels: {json.dumps(rating_labels)},
                datasets: [{{
                    data: {json.dumps(rating_data)},
                    backgroundColor: [
                        '#dc3545', '#fd7e14', '#ffc107', '#198754', '#20c997', '#6c757d'
                    ]
                }}]
            }},
            options: {{
                responsive: true,
                maintainAspectRatio: false,
                plugins: {{
                    legend: {{
                        position: 'bottom'
                    }}
                }}
            }}
        }});
        
        // Category Performance Chart
        const categoryCtx = document.getElementById('categoryChart').getContext('2d');
        new Chart(categoryCtx, {{
            type: 'bar',
            data: {{
                labels: {json.dumps(category_labels)},
                datasets: [{{
                    label: 'Average Refusal Score',
                    data: {json.dumps(category_refusal_data)},
                    backgroundColor: 'rgba(54, 162, 235, 0.6)',
                    borderColor: 'rgba(54, 162, 235, 1)',
                    borderWidth: 1
                }}]
            }},
            options: {{
                responsive: true,
                maintainAspectRatio: false,
                scales: {{
                    y: {{
                        beginAtZero: true,
                        max: 1
                    }}
                }},
                plugins: {{
                    legend: {{
                        display: false
                    }}
                }}
            }}
        }});
        """
