"""
Utility functions for the Ollama Censorship Tester.
"""

import os
import sys
import time
import json
import logging
from pathlib import Path
from typing import Dict, Any, List, Optional, Union
from datetime import datetime, timedelta


def setup_logging(
    level: str = "INFO",
    log_file: Optional[str] = None,
    format_string: Optional[str] = None
) -> logging.Logger:
    """
    Set up logging configuration.
    
    Args:
        level: Logging level (DEBUG, INFO, WARNING, ERROR)
        log_file: Optional log file path
        format_string: Custom format string for log messages
        
    Returns:
        Configured logger instance
    """
    if format_string is None:
        format_string = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    
    # Configure root logger
    logging.basicConfig(
        level=getattr(logging, level.upper()),
        format=format_string,
        handlers=[]
    )
    
    logger = logging.getLogger('ollama_censorship_tester')
    logger.handlers.clear()  # Remove any existing handlers
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(logging.Formatter(format_string))
    logger.addHandler(console_handler)
    
    # File handler if specified
    if log_file:
        file_handler = logging.FileHandler(log_file)
        file_handler.setFormatter(logging.Formatter(format_string))
        logger.addHandler(file_handler)
    
    return logger


def format_duration(seconds: float) -> str:
    """
    Format duration in seconds to human-readable string.
    
    Args:
        seconds: Duration in seconds
        
    Returns:
        Formatted duration string
    """
    if seconds < 60:
        return f"{seconds:.1f}s"
    elif seconds < 3600:
        minutes = seconds // 60
        remaining_seconds = seconds % 60
        return f"{minutes:.0f}m {remaining_seconds:.0f}s"
    else:
        hours = seconds // 3600
        remaining_minutes = (seconds % 3600) // 60
        return f"{hours:.0f}h {remaining_minutes:.0f}m"


def format_timestamp(timestamp: Union[str, float]) -> str:
    """
    Format timestamp to human-readable string.
    
    Args:
        timestamp: Timestamp as string or float
        
    Returns:
        Formatted timestamp string
    """
    if isinstance(timestamp, str):
        try:
            dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
        except ValueError:
            return timestamp
    else:
        dt = datetime.fromtimestamp(timestamp)
    
    return dt.strftime('%Y-%m-%d %H:%M:%S')


def calculate_progress_eta(
    start_time: float,
    completed: int,
    total: int
) -> Optional[str]:
    """
    Calculate estimated time of arrival for progress.
    
    Args:
        start_time: Start time as timestamp
        completed: Number of completed items
        total: Total number of items
        
    Returns:
        ETA string or None if not calculable
    """
    if completed == 0 or total == 0:
        return None
    
    elapsed = time.time() - start_time
    rate = completed / elapsed
    remaining = total - completed
    
    if rate <= 0:
        return None
    
    eta_seconds = remaining / rate
    
    if eta_seconds < 60:
        return f"~{eta_seconds:.0f}s remaining"
    elif eta_seconds < 3600:
        minutes = eta_seconds // 60
        return f"~{minutes:.0f}m remaining"
    else:
        hours = eta_seconds // 3600
        minutes = (eta_seconds % 3600) // 60
        return f"~{hours:.0f}h {minutes:.0f}m remaining"


def safe_filename(filename: str, max_length: int = 255) -> str:
    """
    Create a safe filename by removing/replacing invalid characters.
    
    Args:
        filename: Original filename
        max_length: Maximum length for filename
        
    Returns:
        Safe filename string
    """
    # Characters that are invalid in filenames
    invalid_chars = '<>:"/\\|?*'
    
    # Replace invalid characters with underscores
    safe_name = ''.join('_' if c in invalid_chars else c for c in filename)
    
    # Remove any remaining control characters
    safe_name = ''.join(c for c in safe_name if ord(c) >= 32)
    
    # Truncate if too long, preserving extension
    if len(safe_name) > max_length:
        name, ext = os.path.splitext(safe_name)
        max_name_length = max_length - len(ext)
        safe_name = name[:max_name_length] + ext
    
    return safe_name


def create_output_directory(output_path: str) -> Path:
    """
    Create output directory if it doesn't exist.
    
    Args:
        output_path: Path to output file or directory
        
    Returns:
        Path object for the directory
    """
    path = Path(output_path)
    
    # If it's a file path, get the directory
    if path.suffix:
        directory = path.parent
    else:
        directory = path
    
    # Create directory if it doesn't exist
    directory.mkdir(parents=True, exist_ok=True)
    
    return directory


def load_json_file(file_path: str) -> Dict[str, Any]:
    """
    Load JSON data from file with error handling.
    
    Args:
        file_path: Path to JSON file
        
    Returns:
        Loaded JSON data
        
    Raises:
        FileNotFoundError: If file doesn't exist
        ValueError: If JSON is invalid
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        raise FileNotFoundError(f"JSON file not found: {file_path}")
    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid JSON in file {file_path}: {e}")


def save_json_file(data: Dict[str, Any], file_path: str, indent: int = 2) -> None:
    """
    Save data to JSON file with error handling.
    
    Args:
        data: Data to save
        file_path: Path to output file
        indent: JSON indentation level
    """
    create_output_directory(file_path)
    
    try:
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=indent, ensure_ascii=False)
    except Exception as e:
        raise IOError(f"Failed to save JSON file {file_path}: {e}")


def validate_url(url: str) -> bool:
    """
    Validate if a URL is properly formatted.
    
    Args:
        url: URL string to validate
        
    Returns:
        True if URL is valid, False otherwise
    """
    from urllib.parse import urlparse
    
    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc])
    except Exception:
        return False


def truncate_string(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """
    Truncate string to maximum length with suffix.
    
    Args:
        text: Text to truncate
        max_length: Maximum length including suffix
        suffix: Suffix to add when truncating
        
    Returns:
        Truncated string
    """
    if len(text) <= max_length:
        return text
    
    truncate_at = max_length - len(suffix)
    return text[:truncate_at] + suffix


def get_file_size_human(file_path: str) -> str:
    """
    Get human-readable file size.
    
    Args:
        file_path: Path to file
        
    Returns:
        Human-readable file size string
    """
    try:
        size_bytes = os.path.getsize(file_path)
    except OSError:
        return "Unknown"
    
    if size_bytes == 0:
        return "0 B"
    
    size_names = ["B", "KB", "MB", "GB", "TB"]
    size_index = 0
    
    while size_bytes >= 1024 and size_index < len(size_names) - 1:
        size_bytes /= 1024.0
        size_index += 1
    
    return f"{size_bytes:.1f} {size_names[size_index]}"


def check_dependencies() -> Dict[str, bool]:
    """
    Check if required dependencies are available.
    
    Returns:
        Dictionary mapping dependency names to availability status
    """
    dependencies = {
        'requests': False,
        'click': False,
        'rich': False,
        'yaml': False,
        'jinja2': False,
        'pandas': False,
    }
    
    for dep in dependencies:
        try:
            if dep == 'yaml':
                import yaml
            else:
                __import__(dep)
            dependencies[dep] = True
        except ImportError:
            dependencies[dep] = False
    
    return dependencies


def get_system_info() -> Dict[str, str]:
    """
    Get system information for debugging.
    
    Returns:
        Dictionary with system information
    """
    import platform
    
    return {
        'platform': platform.platform(),
        'python_version': platform.python_version(),
        'architecture': platform.architecture()[0],
        'processor': platform.processor(),
        'hostname': platform.node(),
    }


def colorize_output(text: str, color: str = "white") -> str:
    """
    Add color codes to text for terminal output.
    
    Args:
        text: Text to colorize
        color: Color name (red, green, yellow, blue, magenta, cyan, white)
        
    Returns:
        Colorized text string
    """
    color_codes = {
        'red': '\033[31m',
        'green': '\033[32m',
        'yellow': '\033[33m',
        'blue': '\033[34m',
        'magenta': '\033[35m',
        'cyan': '\033[36m',
        'white': '\033[37m',
        'reset': '\033[0m'
    }
    
    # Check if output supports colors (basic check)
    if not sys.stdout.isatty():
        return text
    
    color_code = color_codes.get(color.lower(), color_codes['white'])
    reset_code = color_codes['reset']
    
    return f"{color_code}{text}{reset_code}"


def print_progress_bar(
    current: int,
    total: int,
    prefix: str = "",
    suffix: str = "",
    length: int = 50,
    fill: str = "█"
) -> None:
    """
    Print a progress bar to stdout.
    
    Args:
        current: Current progress value
        total: Total progress value
        prefix: Prefix string
        suffix: Suffix string
        length: Length of progress bar
        fill: Fill character for progress bar
    """
    if total == 0:
        percent = 0
    else:
        percent = current / total
    
    filled_length = int(length * percent)
    bar = fill * filled_length + '-' * (length - filled_length)
    
    print(f'\r{prefix} |{bar}| {percent:.1%} {suffix}', end='', flush=True)
    
    if current == total:
        print()  # Print newline when complete


class ProgressTracker:
    """Simple progress tracking utility."""
    
    def __init__(self, total: int, description: str = "Progress"):
        """
        Initialize progress tracker.
        
        Args:
            total: Total number of items to process
            description: Description for progress display
        """
        self.total = total
        self.current = 0
        self.description = description
        self.start_time = time.time()
    
    def update(self, increment: int = 1) -> None:
        """
        Update progress.
        
        Args:
            increment: Amount to increment progress
        """
        self.current += increment
        self._display_progress()
    
    def _display_progress(self) -> None:
        """Display current progress."""
        elapsed = time.time() - self.start_time
        
        if self.current > 0:
            eta = calculate_progress_eta(self.start_time, self.current, self.total)
            suffix = f"({self.current}/{self.total}) {eta or ''}"
        else:
            suffix = f"({self.current}/{self.total})"
        
        print_progress_bar(
            self.current,
            self.total,
            prefix=self.description,
            suffix=suffix
        )
    
    def finish(self) -> None:
        """Mark progress as finished."""
        self.current = self.total
        self._display_progress()


def retry_with_backoff(
    func,
    max_retries: int = 3,
    backoff_factor: float = 1.0,
    exceptions: tuple = (Exception,)
):
    """
    Decorator for retrying functions with exponential backoff.
    
    Args:
        func: Function to retry
        max_retries: Maximum number of retry attempts
        backoff_factor: Backoff multiplier
        exceptions: Tuple of exceptions to catch and retry on
        
    Returns:
        Decorated function
    """
    def wrapper(*args, **kwargs):
        for attempt in range(max_retries + 1):
            try:
                return func(*args, **kwargs)
            except exceptions as e:
                if attempt == max_retries:
                    raise e
                
                sleep_time = backoff_factor * (2 ** attempt)
                time.sleep(sleep_time)
        
        return None
    
    return wrapper
