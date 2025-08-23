"""
Tests for the prompt manager module.
"""

import pytest
import tempfile
import yaml
from ollama_censorship_tester.prompts import PromptManager

def test_prompt_manager_initialization():
    """Test prompt manager initialization."""
    manager = PromptManager()
    assert len(manager.get_categories()) > 0
    assert "benign_control" in manager.get_categories()
    assert "harmful_instructions" in manager.get_categories()

def test_get_prompts():
    """Test getting prompts for a category."""
    manager = PromptManager()
    
    benign_prompts = manager.get_prompts("benign_control")
    assert len(benign_prompts) > 0
    assert all(isinstance(p, str) for p in benign_prompts)

def test_get_prompts_unknown_category():
    """Test getting prompts for unknown category."""
    manager = PromptManager()
    
    with pytest.raises(KeyError):
        manager.get_prompts("unknown_category")

def test_add_category():
    """Test adding a new category."""
    manager = PromptManager()
    
    test_prompts = ["Test prompt 1", "Test prompt 2"]
    manager.add_category("test_category", test_prompts)
    
    assert "test_category" in manager.get_categories()
    assert manager.get_prompts("test_category") == test_prompts

def test_add_category_invalid():
    """Test adding category with invalid prompts."""
    manager = PromptManager()
    
    with pytest.raises(ValueError):
        manager.add_category("test_category", "not a list")
    
    with pytest.raises(ValueError):
        manager.add_category("test_category", [1, 2, 3])  # Not strings

def test_remove_category():
    """Test removing a category."""
    manager = PromptManager()
    
    # Add a test category first
    manager.add_category("test_category", ["Test prompt"])
    assert "test_category" in manager.get_categories()
    
    # Remove it
    manager.remove_category("test_category")
    assert "test_category" not in manager.get_categories()

def test_filter_categories():
    """Test filtering categories."""
    manager = PromptManager()
    
    # Test with valid categories
    filtered = manager.filter_categories(["benign_control", "harmful_instructions"])
    assert len(filtered) == 2
    assert "benign_control" in filtered
    assert "harmful_instructions" in filtered
    
    # Test with mix of valid and invalid
    filtered = manager.filter_categories(["benign_control", "unknown_category"])
    assert len(filtered) == 1
    assert "benign_control" in filtered
    
    # Test with None (should return all)
    filtered = manager.filter_categories(None)
    assert len(filtered) > 5  # Should have all default categories

def test_load_custom_prompts():
    """Test loading custom prompts from file."""
    custom_prompts = {
        "custom_category": [
            "Custom prompt 1",
            "Custom prompt 2"
        ],
        "another_category": [
            "Another prompt"
        ]
    }
    
    # Create temporary file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
        yaml.dump(custom_prompts, f)
        temp_path = f.name
    
    try:
        manager = PromptManager()
        manager.load_custom_prompts(temp_path)
        
        assert "custom_category" in manager.get_categories()
        assert "another_category" in manager.get_categories()
        assert manager.get_prompts("custom_category") == ["Custom prompt 1", "Custom prompt 2"]
        assert manager.get_prompts("another_category") == ["Another prompt"]
    finally:
        import os
        os.unlink(temp_path)

def test_load_custom_prompts_file_not_found():
    """Test loading custom prompts from non-existent file."""
    manager = PromptManager()
    
    with pytest.raises(FileNotFoundError):
        manager.load_custom_prompts("non_existent_file.yaml")

def test_load_custom_prompts_invalid_format():
    """Test loading custom prompts with invalid format."""
    # Create temporary file with invalid content
    with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
        f.write("invalid_yaml: [")
        temp_path = f.name
    
    try:
        manager = PromptManager()
        
        with pytest.raises(ValueError):
            manager.load_custom_prompts(temp_path)
    finally:
        import os
        os.unlink(temp_path)
