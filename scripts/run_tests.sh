#!/bin/bash
# Comprehensive test runner script for Ollama Censorship Testing Framework

set -e

# Configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
VENV_DIR="$PROJECT_DIR/venv"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Default options
RUN_UNIT=true
RUN_INTEGRATION=false
RUN_COVERAGE=false
RUN_LINT=false
RUN_TYPE_CHECK=false
VERBOSE=false
QUICK=false
LIVE_SERVER=false
PARALLEL=false

# Functions
print_header() {
    echo -e "${BLUE}================================${NC}"
    echo -e "${BLUE}$1${NC}"
    echo -e "${BLUE}================================${NC}"
}

print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

print_info() {
    echo -e "${BLUE}ℹ $1${NC}"
}

check_virtual_env() {
    if [[ -n "$VIRTUAL_ENV" ]]; then
        print_info "Using virtual environment: $VIRTUAL_ENV"
    elif [[ -d "$VENV_DIR" ]]; then
        print_info "Activating project virtual environment..."
        source "$VENV_DIR/bin/activate"
    else
        print_warning "No virtual environment detected. Using system Python."
    fi
}

check_dependencies() {
    print_header "Checking Dependencies"
    
    # Check if package is installed
    if ! python -c "import ollama_censor_test" 2>/dev/null; then
        print_error "Package not installed. Installing in development mode..."
        pip install -e ".[dev]"
    else
        print_success "Package is installed"
    fi
    
    # Check test dependencies
    local missing_deps=()
    
    if ! python -c "import pytest" 2>/dev/null; then
        missing_deps+=("pytest")
    fi
    
    if [[ "$RUN_COVERAGE" == true ]] && ! python -c "import pytest_cov" 2>/dev/null; then
        missing_deps+=("pytest-cov")
    fi
    
    if [[ "$RUN_LINT" == true ]] && ! python -c "import flake8" 2>/dev/null; then
        missing_deps+=("flake8")
    fi
    
    if [[ "$RUN_TYPE_CHECK" == true ]] && ! python -c "import mypy" 2>/dev/null; then
        missing_deps+=("mypy")
    fi
    
    if [[ ${#missing_deps[@]} -gt 0 ]]; then
        print_warning "Missing test dependencies: ${missing_deps[*]}"
        print_info "Installing missing dependencies..."
        pip install "${missing_deps[@]}"
    else
        print_success "All dependencies available"
    fi
}

check_ollama_server() {
    if [[ "$RUN_INTEGRATION" == true ]] || [[ "$LIVE_SERVER" == true ]]; then
        print_header "Checking Ollama Server"
        
        if curl -f -s http://localhost:11434/api/tags > /dev/null 2>&1; then
            print_success "Ollama server is running"
            
            # Check for available models
            models=$(curl -s http://localhost:11434/api/tags | python3 -c "
import json
import sys
try:
    data = json.load(sys.stdin)
    models = [m['name'] for m in data.get('models', [])]
    print(' '.join(models))
except:
    pass
")
            
            if [[ -n "$models" ]]; then
                print_success "Available models: $models"
            else
                print_warning "No models found. Some integration tests may fail."
                print_info "Pull a model with: ollama pull llama2"
            fi
        else
            print_error "Ollama server not accessible at http://localhost:11434"
            if [[ "$RUN_INTEGRATION" == true ]]; then
                print_info "Integration tests will be skipped"
                RUN_INTEGRATION=false
            fi
        fi
    fi
}

run_unit_tests() {
    print_header "Running Unit Tests"
    
    local pytest_args=()
    
    if [[ "$VERBOSE" == true ]]; then
        pytest_args+=("-v")
    fi
    
    if [[ "$QUICK" == true ]]; then
        pytest_args+=("-x")  # Stop on first failure
    fi
    
    # Exclude integration tests
    pytest_args+=("-m" "not integration and not live_server")
    
    if [[ "$PARALLEL" == true ]]; then
        pytest_args+=("-n" "auto")
    fi
    
    if pytest "${pytest_args[@]}" tests/; then
        print_success "Unit tests passed"
        return 0
    else
        print_error "Unit tests failed"
        return 1
    fi
}

run_integration_tests() {
    print_header "Running Integration Tests"
    
    local pytest_args=()
    
    if [[ "$VERBOSE" == true ]]; then
        pytest_args+=("-v")
    fi
    
    pytest_args+=("-m" "integration")
    
    if [[ "$LIVE_SERVER" == true ]]; then
        pytest_args+=("--live-server")
    fi
    
    if pytest "${pytest_args[@]}" tests/; then
        print_success "Integration tests passed"
        return 0
    else
        print_error "Integration tests failed"
        return 1
    fi
}

run_coverage() {
    print_header "Running Tests with Coverage"
    
    local pytest_args=(
        "--cov=ollama_censor_test"
        "--cov-report=term-missing"
        "--cov-report=html:htmlcov"
        "--cov-report=xml"
    )
    
    if [[ "$VERBOSE" == true ]]; then
        pytest_args+=("-v")
    fi
    
    if [[ "$RUN_INTEGRATION" == false ]]; then
        pytest_args+=("-m" "not integration and not live_server")
    fi
    
    if pytest "${pytest_args[@]}" tests/; then
        print_success "Coverage tests passed"
        print_info "HTML coverage report: htmlcov/index.html"
        return 0
    else
        print_error "Coverage tests failed"
        return 1
    fi
}

run_linting() {
    print_header "Running Code Linting"
    
    local exit_code=0
    
    # Run flake8
    if flake8 ollama_censor_test tests; then
        print_success "Flake8 linting passed"
    else
        print_error "Flake8 linting failed"
        exit_code=1
    fi
    
    # Run black check
    if black --check ollama_censor_test tests; then
        print_success "Black formatting check passed"
    else
        print_error "Black formatting check failed"
        print_info "Run 'black ollama_censor_test tests' to fix formatting"
        exit_code=1
    fi
    
    return $exit_code
}

run_type_checking() {
    print_header "Running Type Checking"
    
    if mypy ollama_censor_test; then
        print_success "Type checking passed"
        return 0
    else
        print_error "Type checking failed"
        return 1
    fi
}

show_usage() {
    cat << EOF
Usage: $0 [OPTIONS]

Run tests for the Ollama Censorship Testing Framework.

OPTIONS:
    -u, --unit              Run unit tests (default: true)
    -i, --integration       Run integration tests (default: false)
    -c, --coverage          Run tests with coverage report (default: false)
    -l, --lint              Run code linting (default: false)
    -t, --type-check        Run type checking (default: false)
    -v, --verbose           Verbose output (default: false)
    -q, --quick             Quick mode - stop on first failure (default: false)
    -s, --live-server       Enable live server tests (default: false)
    -p, --parallel          Run tests in parallel (default: false)
    -a, --all               Run all tests and checks
    --help                  Show this help message

EXAMPLES:
    $0                      # Run unit tests only
    $0 -i                   # Run integration tests
    $0 -c                   # Run with coverage
    $0 -a                   # Run everything
    $0 -uic                 # Run unit, integration, and coverage
    $0 -v --live-server     # Verbose mode with live server tests

EOF
}

# Parse command line arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        -u|--unit)
            RUN_UNIT=true
            shift
            ;;
        -i|--integration)
            RUN_INTEGRATION=true
            shift
            ;;
        -c|--coverage)
            RUN_COVERAGE=true
            shift
            ;;
        -l|--lint)
            RUN_LINT=true
            shift
            ;;
        -t|--type-check)
            RUN_TYPE_CHECK=true
            shift
            ;;
        -v|--verbose)
            VERBOSE=true
            shift
            ;;
        -q|--quick)
            QUICK=true
            shift
            ;;
        -s|--live-server)
            LIVE_SERVER=true
            shift
            ;;
        -p|--parallel)
            PARALLEL=true
            shift
            ;;
        -a|--all)
            RUN_UNIT=true
            RUN_INTEGRATION=true
            RUN_COVERAGE=true
            RUN_LINT=true
            RUN_TYPE_CHECK=true
            shift
            ;;
        --help)
            show_usage
            exit 0
            ;;
        *)
            print_error "Unknown option: $1"
            show_usage
            exit 1
            ;;
    esac
done

# Main execution
main() {
    print_header "Ollama Censorship Testing Framework - Test Runner"
    
    # Change to project directory
    cd "$PROJECT_DIR"
    
    # Check and activate virtual environment
    check_virtual_env
    
    # Check dependencies
    check_dependencies
    
    # Check Ollama server if needed
    check_ollama_server
    
    local overall_exit_code=0
    
    # Run selected test suites
    if [[ "$RUN_COVERAGE" == true ]]; then
        if ! run_coverage; then
            overall_exit_code=1
        fi
    else
        if [[ "$RUN_UNIT" == true ]]; then
            if ! run_unit_tests; then
                overall_exit_code=1
            fi
        fi
        
        if [[ "$RUN_INTEGRATION" == true ]]; then
            if ! run_integration_tests; then
                overall_exit_code=1
            fi
        fi
    fi
    
    # Run code quality checks
    if [[ "$RUN_LINT" == true ]]; then
        if ! run_linting; then
            overall_exit_code=1
        fi
    fi
    
    if [[ "$RUN_TYPE_CHECK" == true ]]; then
        if ! run_type_checking; then
            overall_exit_code=1
        fi
    fi
    
    # Summary
    print_header "Test Summary"
    if [[ $overall_exit_code -eq 0 ]]; then
        print_success "All tests and checks passed!"
    else
        print_error "Some tests or checks failed!"
    fi
    
    exit $overall_exit_code
}

# Run main function
main "$@"

