# Development Guide

This guide covers development setup, testing, and contributing to the IPv6 DDNS Bot project.

## Development Setup

### Prerequisites

- Python 3.8 or higher
- Git
- Virtual environment (recommended)
- Code editor with Python support

### Initial Setup

```bash
# Clone the repository
git clone <repository-url>
cd ddns

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install development dependencies
pip install -e ".[dev]"

# Verify installation
python -m src.main --version
```

### Project Structure

```
ddns/
├── src/                    # Source code
│   ├── __init__.py
│   ├── ipv6_detector.py   # IPv6 detection module
│   ├── cloudflare_client.py # Cloudflare API client
│   ├── config.py          # Configuration management
│   ├── ddns_bot.py        # Main bot orchestrator
│   └── main.py            # Entry point
├── tests/                  # Test suite
│   ├── unit/              # Unit tests
│   ├── integration/       # Integration tests
│   ├── conftest.py        # Pytest configuration
│   └── fixtures/          # Test fixtures
├── docs/                  # Documentation
├── scripts/               # Deployment scripts
├── requirements.txt       # Dependencies
├── pyproject.toml         # Project configuration
├── Makefile              # Development commands
└── README.md             # Project documentation
```

## Development Commands

The project includes a Makefile with common development commands:

```bash
# Run all tests
make test

# Run unit tests only
make test-unit

# Run integration tests only
make test-integration

# Run tests with coverage
make test-coverage

# Format code
make format

# Run linting
make lint

# Clean build artifacts
make clean

# Run the bot once
make run-once

# Run the bot continuously
make run

# Install system-wide
make install
```

## Testing

### Test Structure

- **Unit Tests**: Test individual modules in isolation
- **Integration Tests**: Test complete workflows with mocked dependencies
- **Fixtures**: Shared test data and mock objects

### Running Tests

```bash
# All tests
pytest

# Specific test file
pytest tests/unit/test_ipv6_detector.py

# Specific test method
pytest tests/unit/test_ipv6_detector.py::TestIPv6Detector::test_get_public_ipv6

# With verbose output
pytest -v

# With coverage
pytest --cov=src --cov-report=html
```

### Writing Tests

#### Unit Tests

Test individual functions and methods:

```python
def test_ipv6_validation():
    detector = IPv6Detector()
    assert detector._is_valid_ipv6("2001:db8::1") == True
    assert detector._is_valid_ipv6("192.168.1.1") == False
```

#### Integration Tests

Test complete workflows:

```python
@patch('src.ddns_bot.CloudflareClient')
def test_complete_update_cycle(mock_client_class):
    # Setup mocks
    mock_client = Mock()
    mock_client.test_connection.return_value = True
    mock_client_class.return_value = mock_client
    
    # Test complete workflow
    config = Config(...)
    bot = DDNSBot(config)
    result = bot.run_once()
    assert result == True
```

#### Mocking

Use pytest-mock for mocking external dependencies:

```python
def test_ipv6_detection_with_mock(mocker):
    mock_get = mocker.patch('requests.get')
    mock_get.return_value.text = "2001:db8::1"
    
    detector = IPv6Detector()
    result = detector.get_public_ipv6()
    assert result == "2001:db8::1"
```

### Test Coverage

The project aims for high test coverage:

```bash
# Generate coverage report
pytest --cov=src --cov-report=html

# View coverage report
open htmlcov/index.html
```

Current coverage: 78% (target: 80%+)

## Code Quality

### Linting

The project uses flake8 for linting:

```bash
# Run linting
flake8 src/ tests/

# Auto-fix some issues
autopep8 --in-place --recursive src/ tests/
```

### Formatting

The project uses black for code formatting:

```bash
# Format code
black src/ tests/

# Check formatting
black --check src/ tests/
```

### Type Hints

All functions include type hints:

```python
def get_public_ipv6(self) -> Optional[str]:
    """Get the public IPv6 address."""
    pass
```

## Adding New Features

### 1. Create Feature Branch

```bash
git checkout -b feature/new-feature
```

### 2. Implement Feature

- Follow existing code patterns
- Add type hints
- Include docstrings
- Write tests

### 3. Test Changes

```bash
# Run tests
make test

# Check code quality
make lint
make format
```

### 4. Update Documentation

- Update README.md if needed
- Add API documentation
- Update examples

### 5. Submit Pull Request

- Write clear commit messages
- Include test results
- Describe changes

## Debugging

### Debug Mode

Run with debug logging:

```bash
python -m src.main --log-level DEBUG
```

### Common Issues

1. **Import Errors**
   ```bash
   # Ensure virtual environment is activated
   source venv/bin/activate
   
   # Install in development mode
   pip install -e .
   ```

2. **Test Failures**
   ```bash
   # Run specific failing test
   pytest tests/unit/test_specific.py::test_method -v
   
   # Run with debug output
   pytest -s -v
   ```

3. **Configuration Issues**
   ```bash
   # Test configuration loading
   python -c "from src.config import Config; print(Config.from_env())"
   ```

### Logging

Use appropriate log levels:

```python
import logging

logger = logging.getLogger(__name__)

# Debug information
logger.debug("Detailed debug information")

# General information
logger.info("Operation completed successfully")

# Warning for non-critical issues
logger.warning("Non-critical issue occurred")

# Error for failed operations
logger.error("Operation failed: %s", error_message)
```

## Performance Considerations

### IPv6 Detection

- Uses multiple fallback services
- Implements timeout handling
- Caches results when possible

### Cloudflare API

- Implements request timeouts
- Uses connection pooling
- Handles rate limiting

### Memory Usage

- Minimal memory footprint
- No unnecessary data retention
- Efficient data structures

## Security Considerations

### API Keys

- Never commit API keys to version control
- Use environment variables
- Implement proper access controls

### Input Validation

- Validate all inputs
- Sanitize user data
- Handle edge cases

### Error Handling

- Don't expose sensitive information in errors
- Log errors appropriately
- Implement graceful degradation

## Release Process

### 1. Update Version

Update version in `pyproject.toml`:

```toml
[project]
version = "1.1.0"
```

### 2. Update Changelog

Document changes in `CHANGELOG.md`:

```markdown
## [1.1.0] - 2024-01-01

### Added
- New feature X
- Improved Y

### Changed
- Updated Z

### Fixed
- Bug fix A
```

### 3. Run Tests

```bash
make test
make lint
make format
```

### 4. Create Release

```bash
git tag v1.1.0
git push origin v1.1.0
```

## Contributing

### Code Style

- Follow PEP 8
- Use type hints
- Write comprehensive docstrings
- Include tests for new features

### Commit Messages

Use clear, descriptive commit messages:

```
feat: add IPv6 detection fallback
fix: handle Cloudflare API rate limiting
docs: update installation guide
test: add integration tests for DNS updates
```

### Pull Request Process

1. Fork the repository
2. Create feature branch
3. Make changes
4. Add tests
5. Update documentation
6. Submit pull request

## Resources

- [Python Documentation](https://docs.python.org/3/)
- [Pytest Documentation](https://docs.pytest.org/)
- [Cloudflare API Documentation](https://developers.cloudflare.com/api/)
- [IPv6 Documentation](https://tools.ietf.org/html/rfc2460)
