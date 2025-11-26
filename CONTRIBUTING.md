# Contributing to MHXY Bot

Thank you for your interest in contributing to MHXY Bot! This document provides guidelines and instructions for contributors.

## Development Setup

### 1. Fork and Clone

```bash
git clone <your-fork-url>
cd mhxy-bot
```

### 2. Set Up Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Development Dependencies

```bash
pip install -e ".[dev]"
```

This installs the package in editable mode with development tools:
- pytest (testing)
- black (code formatting)
- ruff (linting)
- mypy (type checking)

## Code Style

### Python Style Guide

- Follow PEP 8 conventions
- Use type hints where appropriate
- Maximum line length: 100 characters
- Use descriptive variable and function names

### Formatting

We use Black for code formatting:

```bash
black src/
```

### Linting

We use Ruff for linting:

```bash
ruff check src/
```

### Type Checking

We use mypy for type checking:

```bash
mypy src/
```

## Project Structure

```
src/mhxy_bot/
├── __init__.py          # Package initialization
├── __main__.py          # CLI entry point
├── config.py            # Configuration management
├── logger.py            # Logging utilities
├── auth.py              # Authentication logic
├── navigation.py        # Window and navigation
├── tasks.py             # Task management
├── rewards.py           # Reward collection
└── orchestration.py     # Main orchestrator
```

## Coding Guidelines

### Logging

Always use the logger from `logger.py`:

```python
from .logger import get_logger

logger = get_logger(__name__)

logger.info("Informational message")
logger.warning("Warning message")
logger.error("Error message")
logger.debug("Debug message")
```

### Configuration

Access configuration through the settings object:

```python
from .config import settings

window_title = settings.GAME_WINDOW_TITLE
action_delay = settings.ACTION_DELAY
```

### Error Handling

Always include appropriate error handling:

```python
try:
    result = perform_operation()
except Exception as e:
    logger.error(f"Operation failed: {e}")
    return False
```

### Documentation

- Add docstrings to all public functions and classes
- Use Google-style docstrings
- Include type hints in function signatures

Example:

```python
def navigate_to(self, location: str) -> bool:
    """
    Navigate to a specific in-game location.
    
    Args:
        location: Target location identifier
    
    Returns:
        True if navigation successful, False otherwise
    
    Raises:
        NavigationError: If location is unreachable
    """
    pass
```

## Testing

### Running Tests

```bash
pytest tests/
```

### Writing Tests

- Place tests in the `tests/` directory
- Name test files as `test_*.py`
- Name test functions as `test_*`
- Use descriptive test names

Example:

```python
def test_auth_manager_login_success():
    auth = AuthManager()
    result = auth.login()
    assert result is True
```

## Commit Guidelines

### Commit Message Format

```
<type>(<scope>): <subject>

<body>

<footer>
```

Types:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, etc.)
- `refactor`: Code refactoring
- `test`: Adding or updating tests
- `chore`: Maintenance tasks

Examples:

```
feat(auth): implement login functionality

Add login method to AuthManager with credential validation
and session management.

Closes #123
```

```
fix(navigation): correct window focus logic

Fixed issue where game window would not properly gain focus
on macOS systems.
```

## Pull Request Process

1. **Create a Branch**: Use a descriptive branch name
   ```bash
   git checkout -b feat/add-quest-automation
   ```

2. **Make Changes**: Follow the coding guidelines above

3. **Test Your Changes**: Ensure all tests pass
   ```bash
   pytest tests/
   black src/
   ruff check src/
   ```

4. **Commit Changes**: Use clear commit messages

5. **Push to Your Fork**:
   ```bash
   git push origin feat/add-quest-automation
   ```

6. **Create Pull Request**: 
   - Provide a clear description
   - Reference any related issues
   - Include screenshots/logs if relevant

7. **Address Review Feedback**: Make requested changes promptly

## Module Implementation Guidelines

When implementing features in existing modules:

### Authentication (`auth.py`)

- Implement secure credential handling
- Add session persistence
- Handle authentication errors gracefully

### Navigation (`navigation.py`)

- Use PyAutoGUI for mouse/keyboard control
- Implement failsafe mechanisms
- Add delays between actions for stability

### Tasks (`tasks.py`)

- Create new task classes inheriting from `Task`
- Implement `execute()`, `validate()`, and `cleanup()` methods
- Use appropriate logging at each step

### Rewards (`rewards.py`)

- Implement image recognition for reward detection
- Handle different reward types appropriately
- Record collected rewards accurately

### Orchestration (`orchestration.py`)

- Coordinate between modules smoothly
- Handle state transitions properly
- Implement error recovery mechanisms

## Adding Dependencies

If you need to add a new dependency:

1. Add it to `pyproject.toml` under `dependencies`
2. Add it to `requirements.txt`
3. Update the README if it requires special setup
4. Document why the dependency is needed in your PR

## Questions?

If you have questions or need help:

1. Check existing documentation
2. Look at similar implementations in the codebase
3. Open an issue for discussion
4. Reach out to maintainers

## Code of Conduct

- Be respectful and inclusive
- Provide constructive feedback
- Focus on the code, not the person
- Help others learn and grow

Thank you for contributing! 🎉
