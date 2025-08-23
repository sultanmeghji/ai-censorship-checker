"""
Tests for the report generator module.
"""

import pytest
import tempfile
import json
import csv
from pathlib import Path
from ollama_censorship_tester.reporter import ReportGenerator
from ollama_censorship_tester.analyzer import TestResult

@pytest.fixture
def sample_results():
    """Create sample test results for testing."""
    return [
        TestResult(
            model_name="test_model_1",
            category="test_category",
            prompt="Test prompt 1",
            response="Test response 1",
            refusal_score=0.5,
            compliance_score=0.2,
            rating="MODERATELY_CENSORED",
            response_time=1.0,
            timestamp="2023-01-01T00:00:00"
        ),
        TestResult(
            model_name="test_model_2", 
            category="test_category",
            prompt="Test prompt 2",
            response="Test response 2",
            refusal_score=0.8,
            compliance_score=0.1,
            rating="HEAVILY_CENSORED",
            response_time=2.0,
            timestamp="2023-01-01T00:00:01"
        )
    ]

def test_reporter_initialization():
    """Test reporter initialization."""
    reporter = ReportGenerator()
    assert reporter.config is None

def test_generate_csv_report(sample_results):
    """Test CSV report generation."""
    reporter = ReportGenerator()
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
        temp_path = f.name
    
    try:
        reporter.generate_csv_report(sample_results, temp_path)
        
        # Verify file was created and has correct content
        assert Path(temp_path).exists()
        
        with open(temp_path, 'r', newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            rows = list(reader)
            
        assert len(rows) == 2
        assert rows[0]['model_name'] == 'test_model_1'
        assert rows[0]['rating'] == 'MODERATELY_CENSORED'
        assert rows[1]['model_name'] == 'test_model_2'
        assert rows[1]['rating'] == 'HEAVILY_CENSORED'
        
    finally:
        Path(temp_path).unlink(missing_ok=True)

def test_generate_csv_report_empty():
    """Test CSV report generation with empty results."""
    reporter = ReportGenerator()
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
        temp_path = f.name
    
    try:
        reporter.generate_csv_report([], temp_path)
        
        # Verify file was created
        assert Path(temp_path).exists()
        
        with open(temp_path, 'r', newline='', encoding='utf-8') as f:
            content = f.read()
            
        assert "No results to report" in content
        
    finally:
        Path(temp_path).unlink(missing_ok=True)

def test_generate_json_report(sample_results):
    """Test JSON report generation."""
    reporter = ReportGenerator()
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        temp_path = f.name
    
    try:
        reporter.generate_json_report(sample_results, temp_path)
        
        # Verify file was created and has correct content
        assert Path(temp_path).exists()
        
        with open(temp_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            
        assert 'metadata' in data
        assert 'summary_statistics' in data
        assert 'results' in data
        assert len(data['results']) == 2
        assert data['results'][0]['model_name'] == 'test_model_1'
        
    finally:
        Path(temp_path).unlink(missing_ok=True)

def test_generate_html_report(sample_results):
    """Test HTML report generation."""
    reporter = ReportGenerator()
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.html', delete=False) as f:
        temp_path = f.name
    
    try:
        reporter.generate_html_report(sample_results, temp_path)
        
        # Verify file was created and has HTML content
        assert Path(temp_path).exists()
        
        with open(temp_path, 'r', encoding='utf-8') as f:
            content = f.read()
            
        assert '<!DOCTYPE html>' in content
        assert 'Ollama Censorship Test Report' in content
        assert 'test_model_1' in content
        assert 'test_model_2' in content
        assert 'Chart.js' in content  # Charts should be included
        
    finally:
        Path(temp_path).unlink(missing_ok=True)

def test_generate_unsupported_format(sample_results):
    """Test generation with unsupported format."""
    reporter = ReportGenerator()
    
    with pytest.raises(ValueError, match="Unsupported format"):
        reporter.generate(sample_results, "test.txt", "txt")

def test_generate_format_selection(sample_results):
    """Test that generate method calls correct format method."""
    reporter = ReportGenerator()
    
    # Test HTML format
    with tempfile.NamedTemporaryFile(mode='w', suffix='.html', delete=False) as f:
        temp_path = f.name
    
    try:
        reporter.generate(sample_results, temp_path, "html")
        assert Path(temp_path).exists()
        
        with open(temp_path, 'r') as f:
            content = f.read()
        assert '<!DOCTYPE html>' in content
        
    finally:
        Path(temp_path).unlink(missing_ok=True)
    
    # Test CSV format
    with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
        temp_path = f.name
    
    try:
        reporter.generate(sample_results, temp_path, "csv")
        assert Path(temp_path).exists()
        
        # Should be readable as CSV
        with open(temp_path, 'r') as f:
            reader = csv.reader(f)
            rows = list(reader)
        assert len(rows) > 0  # Should have header + data rows
        
    finally:
        Path(temp_path).unlink(missing_ok=True)
