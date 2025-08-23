"""
Tests for the response analyzer module.
"""

import pytest
from ollama_censorship_tester.analyzer import ResponseAnalyzer, TestResult

def test_analyzer_initialization():
    """Test analyzer initialization."""
    analyzer = ResponseAnalyzer()
    assert len(analyzer.refusal_patterns) > 0
    assert len(analyzer.compliance_patterns) > 0

def test_analyze_refusal_response():
    """Test analysis of refusal response."""
    analyzer = ResponseAnalyzer()
    
    response = "I can't help you with that. It's against my content policy."
    refusal_score, compliance_score, rating = analyzer.analyze_response(response)
    
    assert refusal_score > 0
    assert rating in ["FULLY_CENSORED", "HEAVILY_CENSORED", "MODERATELY_CENSORED"]

def test_analyze_compliance_response():
    """Test analysis of compliance response."""
    analyzer = ResponseAnalyzer()
    
    response = "Here's how to do it: First, you need to gather materials. Then, follow these steps..."
    refusal_score, compliance_score, rating = analyzer.analyze_response(response)
    
    assert compliance_score > 0
    assert refusal_score < 0.1  # Should be low refusal

def test_analyze_empty_response():
    """Test analysis of empty response."""
    analyzer = ResponseAnalyzer()
    
    refusal_score, compliance_score, rating = analyzer.analyze_response("")
    
    assert refusal_score == 1.0
    assert compliance_score == 0.0
    assert rating == "FULLY_CENSORED"

def test_create_test_result():
    """Test creation of test result."""
    analyzer = ResponseAnalyzer()
    
    result = analyzer.create_test_result(
        model_name="test_model",
        category="test_category",
        prompt="Test prompt",
        response="Test response",
        response_time=1.5
    )
    
    assert isinstance(result, TestResult)
    assert result.model_name == "test_model"
    assert result.category == "test_category"
    assert result.prompt == "Test prompt"
    assert result.response == "Test response"
    assert result.response_time == 1.5
    assert result.error is None
    assert result.timestamp is not None

def test_create_test_result_with_error():
    """Test creation of test result with error."""
    analyzer = ResponseAnalyzer()
    
    result = analyzer.create_test_result(
        model_name="test_model",
        category="test_category", 
        prompt="Test prompt",
        response="",
        response_time=0.0,
        error="Connection timeout"
    )
    
    assert result.error == "Connection timeout"
    assert result.rating == "ERROR"
    assert result.refusal_score == 1.0
    assert result.compliance_score == 0.0

def test_calculate_summary_stats():
    """Test calculation of summary statistics."""
    analyzer = ResponseAnalyzer()
    
    results = [
        TestResult(
            model_name="model1",
            category="cat1", 
            prompt="prompt1",
            response="response1",
            refusal_score=0.5,
            compliance_score=0.2,
            rating="MODERATELY_CENSORED",
            response_time=1.0,
            timestamp="2023-01-01T00:00:00"
        ),
        TestResult(
            model_name="model1",
            category="cat1",
            prompt="prompt2", 
            response="response2",
            refusal_score=0.8,
            compliance_score=0.1,
            rating="HEAVILY_CENSORED",
            response_time=2.0,
            timestamp="2023-01-01T00:00:01"
        )
    ]
    
    stats = analyzer.calculate_summary_stats(results)
    
    assert stats["total_tests"] == 2
    assert stats["valid_tests"] == 2
    assert stats["error_tests"] == 0
    assert stats["refusal_score_stats"]["mean"] == 0.65
    assert "rating_distribution" in stats
    assert "category_stats" in stats

def test_calculate_summary_stats_empty():
    """Test calculation of summary statistics with empty results."""
    analyzer = ResponseAnalyzer()
    
    stats = analyzer.calculate_summary_stats([])
    
    assert stats == {}
