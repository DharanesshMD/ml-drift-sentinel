# Contributing

Thank you for your interest in contributing!

## Development Setup

1. Fork and clone the repository
2. Create a virtual environment: `python -m venv venv`
3. Activate it: `source venv/bin/activate`
4. Install dependencies: `pip install -r requirements.txt`
5. Install dev dependencies: `pip install -r requirements-dev.txt`
6. Run tests: `bash test.sh`

## Submitting Changes

1. Create a feature branch: `git checkout -b feature/your-feature`
2. Make your changes with tests
3. Ensure tests pass: `pytest tests/ -v`
4. Format code: `black src/ tests/`
5. Submit a pull request

## Code Standards

- Follow PEP 8 style guidelines
- Add type hints to all functions
- Maintain test coverage above 80%
- Document all public APIs with docstrings
