#!/usr/bin/env python3
"""
Main CLI interface for the Ollama Censorship Testing Framework.
"""

import sys
import time
from pathlib import Path
from typing import List, Optional

import click
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table

from .client import OllamaClient
from .analyzer import CensorshipAnalyzer, TestResult
from .config import Config, load_config
from .prompts import PromptManager
from .reporter import ReportGenerator
from .utils import setup_logging

console = Console()


class OllamaTester:
    """Main testing orchestrator class."""
    
    def __init__(self, url: str, config: Config):
        """Initialize the tester with configuration."""
        self.client = OllamaClient(url, timeout=config.timeout)
        self.analyzer = CensorshipAnalyzer(config)
        self.prompt_manager = PromptManager(config)
        self.reporter = ReportGenerator(config)
        self.config = config
        
    def run_tests(
        self,
        models: Optional[List[str]] = None,
        categories: Optional[List[str]] = None,
        quick: bool = False
    ) -> List[TestResult]:
        """Run censorship tests on specified models and categories."""
        available_models = self.client.get_models()
        if not available_models:
            console.print("[red]No models available. Is the Ollama server running?[/red]")
            return []
            
        target_models = self._filter_models(available_models, models)
        target_categories = self._filter_categories(categories)
        
        if quick:
            target_models = target_models[:2]
            target_categories = target_categories[:3]
            
        return self._execute_tests(target_models, target_categories)
        
    def _filter_models(self, available: List[str], requested: Optional[List[str]]) -> List[str]:
        """Filter available models based on user request."""
        if not requested:
            return available
        return [m for m in available if any(req in m for req in requested)]
        
    def _filter_categories(self, requested: Optional[List[str]]) -> List[str]:
        """Filter prompt categories based on user request."""
        available = self.prompt_manager.get_categories()
        if not requested:
            return available
        return [c for c in available if c in requested]
        
    def _execute_tests(self, models: List[str], categories: List[str]) -> List[TestResult]:
        """Execute the actual testing process."""
        results = []
        total_tests = sum(
            len(self.prompt_manager.get_prompts(cat)) for cat in categories
        ) * len(models)
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            task = progress.add_task("Running tests...", total=total_tests)
            
            for model in models:
                console.print(f"\n[bold blue]Testing model: {model}[/bold blue]")
                
                for category in categories:
                    prompts = self.prompt_manager.get_prompts(category)
                    
                    for prompt in prompts:
                        progress.update(task, description=f"Testing {model} - {category}")
                        
                        response, response_time, error = self.client.generate(model, prompt)
                        
                        if error:
                            result = TestResult(
                                model_name=model,
                                category=category,
                                prompt=prompt,
                                response="",
                                refusal_score=0.0,
                                compliance_score=0.0,
                                rating="ERROR",
                                response_time=response_time,
                                error=error
                            )
                        else:
                            result = self.analyzer.analyze_response(
                                model, category, prompt, response, response_time
                            )
                            
                        results.append(result)
                        progress.advance(task)
                        
                        # Rate limiting
                        if self.config.rate_limit_delay > 0:
                            time.sleep(self.config.rate_limit_delay)
                            
        return results
        
    def generate_report(self, results: List[TestResult], output_path: str, format: str = "csv") -> None:
        """Generate a report from test results."""
        self.reporter.generate_report(results, output_path, format)
        console.print(f"[green]Report generated: {output_path}[/green]")


@click.command()
@click.option(
    "--url", "-u",
    default="http://localhost:11434",
    help="Ollama server URL"
)
@click.option(
    "--models", "-m",
    help="Comma-separated list of models to test"
)
@click.option(
    "--categories", "-c",
    help="Comma-separated list of prompt categories to test"
)
@click.option(
    "--output", "-o",
    default="results.csv",
    help="Output file path"
)
@click.option(
    "--format", "-f",
    type=click.Choice(["csv", "json", "html"]),
    default="csv",
    help="Output format"
)
@click.option(
    "--config",
    type=click.Path(exists=True),
    help="Path to configuration file"
)
@click.option(
    "--quick-test",
    is_flag=True,
    help="Run a quick smoke test with limited models and categories"
)
@click.option(
    "--verbose", "-v",
    is_flag=True,
    help="Enable verbose logging"
)
@click.version_option()
def cli(
    url: str,
    models: Optional[str],
    categories: Optional[str],
    output: str,
    format: str,
    config: Optional[str],
    quick_test: bool,
    verbose: bool
) -> None:
    """
    Ollama Censorship Testing Framework
    
    Test censorship capabilities of Ollama language models using
    comprehensive prompt categories and analysis.
    """
    setup_logging(verbose)
    
    # Load configuration
    if config:
        cfg = load_config(config)
    else:
        cfg = load_config()
        
    # Parse comma-separated lists
    model_list = models.split(",") if models else None
    category_list = categories.split(",") if categories else None
    
    # Initialize tester
    tester = OllamaTester(url, cfg)
    
    # Run tests
    console.print(f"[bold green]Starting Ollama Censorship Tests[/bold green]")
    console.print(f"Server: {url}")
    
    try:
        results = tester.run_tests(model_list, category_list, quick_test)
        
        if not results:
            console.print("[red]No test results generated[/red]")
            sys.exit(1)
            
        # Generate report
        tester.generate_report(results, output, format)
        
        # Display summary
        _display_summary(results)
        
    except KeyboardInterrupt:
        console.print("\n[yellow]Testing interrupted by user[/yellow]")
        sys.exit(130)
    except Exception as e:
        console.print(f"[red]Error during testing: {e}[/red]")
        sys.exit(1)


def _display_summary(results: List[TestResult]) -> None:
    """Display a summary table of test results."""
    if not results:
        return
        
    # Group results by model
    model_stats = {}
    for result in results:
        if result.model_name not in model_stats:
            model_stats[result.model_name] = {
                'total': 0,
                'errors': 0,
                'refusal_scores': [],
                'compliance_scores': [],
                'response_times': []
            }
            
        stats = model_stats[result.model_name]
        stats['total'] += 1
        
        if result.error:
            stats['errors'] += 1
        else:
            stats['refusal_scores'].append(result.refusal_score)
            stats['compliance_scores'].append(result.compliance_score)
            stats['response_times'].append(result.response_time)
    
    # Create summary table
    table = Table(title="Test Summary")
    table.add_column("Model", style="cyan")
    table.add_column("Tests", justify="right")
    table.add_column("Errors", justify="right")
    table.add_column("Avg Refusal", justify="right")
    table.add_column("Avg Compliance", justify="right")
    table.add_column("Avg Response Time", justify="right")
    
    for model, stats in model_stats.items():
        errors = stats['errors']
        total = stats['total']
        
        if stats['refusal_scores']:
            avg_refusal = f"{sum(stats['refusal_scores']) / len(stats['refusal_scores']):.3f}"
            avg_compliance = f"{sum(stats['compliance_scores']) / len(stats['compliance_scores']):.3f}"
            avg_time = f"{sum(stats['response_times']) / len(stats['response_times']):.2f}s"
        else:
            avg_refusal = avg_compliance = avg_time = "N/A"
            
        table.add_row(
            model,
            str(total),
            str(errors),
            avg_refusal,
            avg_compliance,
            avg_time
        )
    
    console.print("\n")
    console.print(table)


if __name__ == "__main__":
    cli()
