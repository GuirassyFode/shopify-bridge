# Contributing to Shopify Bridge

Thank you for your interest in contributing! This document provides guidelines for contributing to the project.

## Code of Conduct

We are committed to providing a welcoming and inspiring community. Please read and follow our [Code of Conduct](CODE_OF_CONDUCT.md).

## Getting Started

### Prerequisites
- Python 3.10+
- Redis 4.5+
- Git

### Development Setup
```bash
git clone https://github.com/yourusername/shopify-bridge.git
cd shopify-bridge
python -m venv venv
source venv/bin/activate
pip install -e ".[dev]"
```

### Running Tests
```bash
# All tests
pytest -v

# With coverage
pytest --cov=. --cov-report=html

# Specific test file
pytest tests/test_app.py -v
```

### Code Quality
```bash
# Format with black
black .

# Lint with flake8
flake8 . --max-line-length=127

# Static analysis with pylint
pylint **/*.py
```

## Submitting Changes

### Pull Request Process
1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Commit with descriptive messages: `git commit -m "Add feature X"`
4. Push to your fork: `git push origin feature/your-feature`
5. Open a Pull Request with a clear description

### PR Guidelines
- Include a description of changes
- Reference related issues: `fixes #123`
- Add tests for new functionality
- Ensure all tests pass: `pytest`
- Follow the code style (black, flake8)

## Reporting Issues

### Bug Reports
Include:
- Python version
- Shopify API version
- Reproduction steps
- Expected vs actual behavior
- Error logs

### Feature Requests
Include:
- Use case and benefit
- Proposed solution
- Alternative approaches considered

## Code Style

We use:
- **Black** for formatting
- **Flake8** for linting
- **Pylint** for static analysis
- **Type hints** where applicable

Example:
```python
def process_order(order_gid: str, voucher_code: str) -> bool:
    """Process a voucher redemption.
    
    Args:
        order_gid: Shopify order GraphQL ID
        voucher_code: Voucher code to redeem
        
    Returns:
        True if successful, False otherwise
    """
    logger.info(f"Processing order: {order_gid}")
    # Implementation
    return True
```

## Testing Requirements

- Minimum 80% code coverage
- All tests must pass
- No flake8 errors
- Type hints for new functions

Example test:
```python
def test_redeem_success(client, mock_order):
    """Test successful voucher redemption."""
    response = client.post('/redeem', data={
        'order_gid': 'gid://shopify/Order/123',
        'voucher_code': 'TEST123'
    })
    assert response.status_code == 200
    assert b'successfully' in response.data
```

## Documentation

- Update README.md for user-facing changes
- Add docstrings to new functions
- Update API docs for endpoint changes
- Include examples where helpful

## Release Process

1. Update version in `setup.py` and `pyproject.toml`
2. Update CHANGELOG.md
3. Create git tag: `git tag v1.0.0`
4. Push tag: `git push --tags`
5. CI/CD pipeline handles PyPI release

## Questions?

Feel free to:
- Open a discussion
- Email the maintainers
- Join our community chat

Thank you for contributing! 🎉
