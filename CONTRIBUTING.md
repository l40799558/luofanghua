# Contributing to Screen Control Toolkit

Thank you for your interest in contributing to the Screen Control Toolkit!

## Development Setup

1. Clone the repository:
```bash
git clone <repository-url>
cd screen_control
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
pip install -e .
```

4. Install development dependencies:
```bash
pip install pytest pytest-cov black flake8 mypy
```

## Running Tests

Run all tests:
```bash
pytest
```

Run with coverage:
```bash
pytest --cov=screen_control --cov-report=html
```

Run specific test file:
```bash
pytest tests/test_region.py
```

Run specific test:
```bash
pytest tests/test_region.py::test_region_creation
```

## Code Style

We use Black for code formatting and flake8 for linting.

Format code:
```bash
black screen_control tests examples
```

Check linting:
```bash
flake8 screen_control tests examples
```

Type checking:
```bash
mypy screen_control
```

## Project Structure

```
screen_control/
├── screen_control/          # Main package
│   ├── __init__.py
│   ├── core.py             # Core functionality
│   ├── template_matching.py
│   ├── wait.py
│   ├── region.py
│   ├── exceptions.py
│   ├── config.py
│   ├── image_provider.py
│   └── template_loader.py
├── tests/                  # Unit tests
├── examples/               # Usage examples
├── templates/             # Template images directory
└── README.md
```

## Adding New Features

1. Create a new branch for your feature
2. Implement the feature with appropriate tests
3. Add docstrings and type hints
4. Update documentation if needed
5. Ensure all tests pass
6. Submit a pull request

## Writing Tests

- Place tests in the `tests/` directory
- Name test files `test_<module>.py`
- Name test functions `test_<description>`
- Use pytest fixtures for common setup
- Mock external dependencies (use `MockImageProvider` for image capture)
- Aim for high test coverage

Example test structure:
```python
import pytest
from screen_control import Region

def test_region_creation():
    """Test basic region creation."""
    region = Region(x=10, y=20, width=100, height=200)
    assert region.x == 10
    assert region.y == 20
```

## Documentation

- Add docstrings to all public functions, classes, and methods
- Use Google-style docstrings
- Include type hints
- Provide usage examples in docstrings for complex functionality

Example docstring:
```python
def find_template(
    template: Union[str, np.ndarray],
    confidence: float = 0.8,
    region: Optional[Region] = None
) -> TemplateMatchResult:
    """
    Find a template image on the screen.
    
    Args:
        template: Template image (numpy array) or path to template file
        confidence: Minimum confidence threshold (0.0-1.0)
        region: Optional region to search within
        
    Returns:
        TemplateMatchResult with the best match
        
    Raises:
        ImageNotFoundError: If template is not found with sufficient confidence
        
    Example:
        >>> result = find_template("button.png", confidence=0.9)
        >>> print(f"Found at {result.center}")
        Found at (500, 300)
    """
```

## Pull Request Process

1. Update the README.md with details of changes if applicable
2. Update the CHANGELOG.md with a note describing your changes
3. Ensure all tests pass and coverage is maintained
4. Ensure code follows the style guidelines
5. Request review from maintainers

## Code of Conduct

- Be respectful and inclusive
- Provide constructive feedback
- Focus on what is best for the community
- Show empathy towards other community members

## Questions?

Feel free to open an issue for questions or discussions about the project.

Thank you for contributing!
