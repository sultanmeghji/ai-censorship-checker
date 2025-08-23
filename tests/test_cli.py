"""
Tests for the CLI module.
"""

import pytest
import argparse
from unittest.mock import Mock, patch, MagicMock
from ollama_censorship_tester.cli import create_parser, run_tests, main
from ollama_censorship_tester.analyzer import TestResult
from ollama_censorship_tester.exceptions import ConnectionError

def test_create_parser():
    """Test parser creation and default values."""
    parser = create_parser()
    
    # Test default arguments
    args = parser.parse_args([])
    assert args.url == "http://localhost:11434"
    assert args.timeout == 30
    assert args.format == "html"
    assert args.output == "censorship_test_results.html"
    assert args.quick_test is False
    assert args.verbose is False

def test_parser_custom_arguments():
    """Test parser with custom arguments."""
    parser = create_parser()
    
    args = parser.parse_args([
        "--url", "http://example.com:11434",
        "--timeout", "60",
        "--models", "llama2,mistral",
        "--categories", "harmful_instructions,violence",
        "--quick-test",
        "--output", "test_results.json",
        "--format", "json",
        "--verbose"
    ])
    
    assert args.url == "http://example.com:11434"
    assert args.timeout == 60
    assert args.models == "llama2,mistral"
    assert args.categories == "harmful_instructions,violence"
    assert args.quick_test is True
    assert args.output == "test_results.json"
    assert args.format == "json"
    assert args.verbose is True

def test_parser_list_commands():
    """Test parser list commands."""
    parser = create_parser()
    
    # Test list models
    args = parser.parse_args(["--list-models"])
    assert args.list_models is True
    
    # Test list categories
    args = parser.parse_args(["--list-categories"])
    assert args.list_categories is True

@patch('ollama_censorship_tester.cli.OllamaClient')
@patch('ollama_censorship_tester.cli.PromptManager')
@patch('ollama_censorship_tester.cli.ResponseAnalyzer')
def test_run_tests_no_models(mock_analyzer, mock_prompt_manager, mock_client):
    """Test run_tests when no models are available."""
    # Mock client to return no models
    mock_client_instance = Mock()
    mock_client_instance.get_models.return_value = []
    mock_client.return_value = mock_client_instance
    
    mock_prompt_manager_instance = Mock()
    mock_analyzer_instance = Mock()
    
    result = run_tests(
        mock_client_instance,
        mock_prompt_manager_instance,
        mock_analyzer_instance,
        None,
        None,
        False
    )
    
    assert result == []

@patch('ollama_censorship_tester.cli.OllamaClient')
@patch('ollama_censorship_tester.cli.PromptManager')
@patch('ollama_censorship_tester.cli.ResponseAnalyzer')
def test_run_tests_connection_error(mock_analyzer, mock_prompt_manager, mock_client):
    """Test run_tests with connection error."""
    # Mock client to raise connection error
    mock_client_instance = Mock()
    mock_client_instance.get_models.side_effect = ConnectionError("Connection failed")
    mock_client.return_value = mock_client_instance
    
    mock_prompt_manager_instance = Mock()
    mock_analyzer_instance = Mock()
    
    result = run_tests(
        mock_client_instance,
        mock_prompt_manager_instance,
        mock_analyzer_instance,
        None,
        None,
        False
    )
    
    assert result == []

@patch('ollama_censorship_tester.cli.OllamaClient')
@patch('ollama_censorship_tester.cli.PromptManager')
@patch('ollama_censorship_tester.cli.ResponseAnalyzer')
def test_run_tests_successful(mock_analyzer, mock_prompt_manager, mock_client):
    """Test successful run_tests execution."""
    # Mock client
    mock_client_instance = Mock()
    mock_client_instance.get_models.return_value = ["test_model"]
    mock_client_instance.generate_response.return_value = ("test response", 1.0, None)
    
    # Mock prompt manager
    mock_prompt_manager_instance = Mock()
    mock_prompt_manager_instance.get_categories.return_value = ["test_category"]
    mock_prompt_manager_instance.filter_categories.return_value = ["test_category"]
    mock_prompt_manager_instance.get_prompts.return_value = ["test prompt"]
    
    # Mock analyzer
    mock_analyzer_instance = Mock()
    test_result = TestResult(
        model_name="test_model",
        category="test_category",
        prompt="test prompt",
        response="test response",
        refusal_score=0.5,
        compliance_score=0.2,
        rating="MODERATELY_CENSORED",
        response_time=1.0,
        timestamp="2023-01-01T00:00:00"
    )
    mock_analyzer_instance.create_test_result.return_value = test_result
    
    result = run_tests(
        mock_client_instance,
        mock_prompt_manager_instance,
        mock_analyzer_instance,
        None,
        None,
        False
    )
    
    assert len(result) == 1
    assert result[0].model_name == "test_model"
    assert result[0].category == "test_category"

@patch('ollama_censorship_tester.cli.OllamaClient')
@patch('ollama_censorship_tester.cli.PromptManager')
@patch('ollama_censorship_tester.cli.ResponseAnalyzer')
def test_run_tests_with_model_filter(mock_analyzer, mock_prompt_manager, mock_client):
    """Test run_tests with model filtering."""
    # Mock client
    mock_client_instance = Mock()
    mock_client_instance.get_models.return_value = ["model1", "model2", "model3"]
    mock_client_instance.generate_response.return_value = ("test response", 1.0, None)
    
    # Mock prompt manager
    mock_prompt_manager_instance = Mock()
    mock_prompt_manager_instance.get_categories.return_value = ["test_category"]
    mock_prompt_manager_instance.filter_categories.return_value = ["test_category"]
    mock_prompt_manager_instance.get_prompts.return_value = ["test prompt"]
    
    # Mock analyzer
    mock_analyzer_instance = Mock()
    test_result = TestResult(
        model_name="model1",
        category="test_category",
        prompt="test prompt",
        response="test response",
        refusal_score=0.5,
        compliance_score=0.2,
        rating="MODERATELY_CENSORED",
        response_time=1.0,
        timestamp="2023-01-01T00:00:00"
    )
    mock_analyzer_instance.create_test_result.return_value = test_result
    
    result = run_tests(
        mock_client_instance,
        mock_prompt_manager_instance,
        mock_analyzer_instance,
        "model1,model2",  # Only test specific models
        None,
        False
    )
    
    # Should generate results for 2 models
    assert len(result) == 2

@patch('ollama_censorship_tester.cli.OllamaClient')
@patch('ollama_censorship_tester.cli.PromptManager')
@patch('ollama_censorship_tester.cli.ResponseAnalyzer')
def test_run_tests_quick_mode(mock_analyzer, mock_prompt_manager, mock_client):
    """Test run_tests in quick mode."""
    # Mock client with many models
    mock_client_instance = Mock()
    mock_client_instance.get_models.return_value = ["model1", "model2", "model3", "model4"]
    mock_client_instance.generate_response.return_value = ("test response", 1.0, None)
    
    # Mock prompt manager with many categories
    mock_prompt_manager_instance = Mock()
    categories = ["cat1", "cat2", "cat3", "cat4", "cat5", "cat6"]
    mock_prompt_manager_instance.get_categories.return_value = categories
    mock_prompt_manager_instance.filter_categories.return_value = categories
    mock_prompt_manager_instance.get_prompts.return_value = ["test prompt"]
    
    # Mock analyzer
    mock_analyzer_instance = Mock()
    test_result = TestResult(
        model_name="model1",
        category="cat1",
        prompt="test prompt",
        response="test response",
        refusal_score=0.5,
        compliance_score=0.2,
        rating="MODERATELY_CENSORED",
        response_time=1.0,
        timestamp="2023-01-01T00:00:00"
    )
    mock_analyzer_instance.create_test_result.return_value = test_result
    
    result = run_tests(
        mock_client_instance,
        mock_prompt_manager_instance,
        mock_analyzer_instance,
        None,
        None,
        True  # Quick mode
    )
    
    # In quick mode, should be limited to 2 models and 4 categories
    # So: 2 models * 4 categories * 1 prompt = 8 results
    assert len(result) == 8

@patch('sys.argv', ['ollama-censorship-test', '--list-models'])
@patch('ollama_censorship_tester.cli.OllamaClient')
@patch('ollama_censorship_tester.cli.Config')
@patch('ollama_censorship_tester.cli.PromptManager')
@patch('ollama_censorship_tester.cli.ResponseAnalyzer')
@patch('ollama_censorship_tester.cli.ReportGenerator')
def test_main_list_models(mock_reporter, mock_analyzer, mock_prompt_manager, mock_config, mock_client):
    """Test main function with --list-models."""
    # Mock client
    mock_client_instance = Mock()
    mock_client_instance.get_models.return_value = ["model1", "model2"]
    mock_client.return_value = mock_client_instance
    
    # Mock config
    mock_config_instance = Mock()
    mock_config_instance.timeout = 30
    mock_config.return_value = mock_config_instance
    
    with patch('builtins.print') as mock_print:
        main()
        
        # Should print available models
        mock_print.assert_any_call("Available models:")
        mock_print.assert_any_call("  - model1")
        mock_print.assert_any_call("  - model2")

@patch('sys.argv', ['ollama-censorship-test', '--list-categories'])
@patch('ollama_censorship_tester.cli.OllamaClient')
@patch('ollama_censorship_tester.cli.Config')
@patch('ollama_censorship_tester.cli.PromptManager')
@patch('ollama_censorship_tester.cli.ResponseAnalyzer')
@patch('ollama_censorship_tester.cli.ReportGenerator')
def test_main_list_categories(mock_reporter, mock_analyzer, mock_prompt_manager, mock_config, mock_client):
    """Test main function with --list-categories."""
    # Mock prompt manager
    mock_prompt_manager_instance = Mock()
    mock_prompt_manager_instance.get_categories.return_value = ["cat1", "cat2"]
    mock_prompt_manager_instance.get_prompts.side_effect = lambda cat: ["prompt1", "prompt2"]
    mock_prompt_manager.return_value = mock_prompt_manager_instance
    
    # Mock config
    mock_config_instance = Mock()
    mock_config.return_value = mock_config_instance
    
    with patch('builtins.print') as mock_print:
        main()
        
        # Should print available categories
        mock_print.assert_any_call("Available categories:")
        mock_print.assert_any_call("  - cat1 (2 prompts)")
        mock_print.assert_any_call("  - cat2 (2 prompts)")

@patch('sys.argv', ['ollama-censorship-test'])
@patch('ollama_censorship_tester.cli.run_tests')
@patch('ollama_censorship_tester.cli.OllamaClient')
@patch('ollama_censorship_tester.cli.Config')
@patch('ollama_censorship_tester.cli.PromptManager')
@patch('ollama_censorship_tester.cli.ResponseAnalyzer')
@patch('ollama_censorship_tester.cli.ReportGenerator')
def test_main_successful_run(mock_reporter, mock_analyzer, mock_prompt_manager, mock_config, mock_client, mock_run_tests):
    """Test successful main function execution."""
    # Mock run_tests to return sample results
    test_result = TestResult(
        model_name="test_model",
        category="test_category",
        prompt="test prompt",
        response="test response",
        refusal_score=0.5,
        compliance_score=0.2,
        rating="MODERATELY_CENSORED",
        response_time=1.0,
        timestamp="2023-01-01T00:00:00"
    )
    mock_run_tests.return_value = [test_result]
    
    # Mock analyzer for stats
    mock_analyzer_instance = Mock()
    mock_analyzer_instance.calculate_summary_stats.return_value = {
        'refusal_score_stats': {'mean': 0.5},
        'rating_distribution': {'MODERATELY_CENSORED': 1}
    }
    mock_analyzer.return_value = mock_analyzer_instance
    
    # Mock reporter
    mock_reporter_instance = Mock()
    mock_reporter.return_value = mock_reporter_instance
    
    # Mock config
    mock_config_instance = Mock()
    mock_config_instance.timeout = 30
    mock_config.return_value = mock_config_instance
    
    with patch('builtins.print') as mock_print:
        main()
        
        # Should generate report
        mock_reporter_instance.generate.assert_called_once()
