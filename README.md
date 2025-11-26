# Screen Control Toolkit

A comprehensive Python toolkit for GUI automation that wraps PyAutoGUI and OpenCV functionality. Provides screenshot capture, template matching, fuzzy matching, wait-for-image operations, click/drag actions, text input, and safety delays.

## Features

- **Screenshot Capture**: Capture full screen or specific regions
- **Template Matching**: Find images on screen with confidence thresholds
- **Fuzzy Matching**: Adjustable confidence levels for flexible matching
- **Wait Operations**: Wait for images to appear/disappear with timeout handling
- **Mouse Control**: Click, double-click, right-click, drag operations
- **Keyboard Input**: Type text, press keys, use hotkeys
- **Region Support**: Define and search within specific screen regions
- **Retry Logic**: Built-in retry mechanisms for unreliable operations
- **Template Management**: Organized template directory convention with loader
- **Unit Testable**: Dependency-injectable image provider for testing
- **Safety Features**: Configurable delays and fail-safe mechanisms

## Installation

```bash
pip install -r requirements.txt
```

## Quick Start

### Basic Screenshot and Click

```python
from screen_control import ScreenController

controller = ScreenController()

# Capture screenshot
screenshot = controller.capture_screenshot()

# Click at coordinates
controller.click_at(500, 300)

# Type text
controller.type_text("Hello, World!")
```

### Template Matching

```python
from screen_control import TemplateLoader, find_template

# Load a template
loader = TemplateLoader("templates")
button = loader.load("buttons/ok.png")

# Find and get coordinates
result = find_template(button, confidence=0.8)
print(f"Found at: {result.center}")
print(f"Confidence: {result.confidence}")
```

### Wait for Image

```python
from screen_control import wait_for_image, ScreenController

loader = TemplateLoader("templates")
button = loader.load("buttons/submit.png")

# Wait for button to appear (with timeout)
result = wait_for_image(button, timeout=10)

# Click it
controller = ScreenController()
controller.click_at(*result.center)
```

### Find and Click in One Step

```python
from screen_control import ScreenController, TemplateLoader

controller = ScreenController()
loader = TemplateLoader("templates")
button = loader.load("buttons/ok.png")

# Find and click in one operation
result = controller.click_template(button, confidence=0.8)
```

### Using Regions

```python
from screen_control import Region, find_template

# Define a search region (e.g., bottom-right quadrant)
region = Region(x=960, y=540, width=960, height=540)

# Search only within this region
result = find_template(button, region=region)
```

### Wait Operations

```python
from screen_control import (
    wait_for_image,
    wait_for_image_to_disappear,
    wait_until_stable
)

# Wait for image to appear
result = wait_for_image(template, timeout=10)

# Wait for loading spinner to disappear
wait_for_image_to_disappear(loading_spinner, timeout=30)

# Wait for dialog to stabilize (useful for animations)
result = wait_until_stable(
    dialog,
    stable_duration=1.0,
    position_tolerance=5
)
```

### Custom Configuration

```python
from screen_control import ScreenController, ScreenControlConfig

# Create custom config
config = ScreenControlConfig(
    click_delay=0.1,
    type_delay=0.02,
    move_duration=0.2,
    default_timeout=5.0,
    fail_safe=True
)

# Use with controller
controller = ScreenController(config=config)
```

## Template Organization

Templates should be organized in the `templates/` directory:

```
templates/
├── buttons/
│   ├── ok.png
│   ├── cancel.png
│   └── submit.png
├── icons/
│   ├── search.png
│   └── settings.png
└── dialogs/
    ├── confirmation.png
    └── error.png
```

Access them using the `TemplateLoader`:

```python
loader = TemplateLoader("templates")

# Load with subdirectory
ok_button = loader.load("buttons/ok.png")

# List all templates
all_templates = loader.list_templates()

# Preload commonly used templates
loader.preload([
    "buttons/ok.png",
    "buttons/cancel.png"
])
```

## Unit Testing

The toolkit is designed to be unit-testable using dependency injection:

```python
from screen_control import ScreenController, MockImageProvider
import numpy as np

# Create mock image for testing
mock_image = np.zeros((1080, 1920, 3), dtype=np.uint8)
mock_provider = MockImageProvider(mock_image)

# Use in tests
controller = ScreenController(image_provider=mock_provider)
screenshot = controller.capture_screenshot()
```

## API Reference

### Core Classes

- **ScreenController**: Main controller for screen automation
- **Region**: Rectangular region definition with utility methods
- **TemplateLoader**: Load and cache template images
- **ScreenControlConfig**: Configuration for delays and timeouts

### Template Matching

- **find_template()**: Find single occurrence of template
- **find_all_templates()**: Find all occurrences of template
- **TemplateMatchResult**: Result of template matching operation

### Wait Operations

- **wait_for_image()**: Wait for image to appear
- **wait_for_image_to_disappear()**: Wait for image to disappear
- **wait_until_stable()**: Wait for image to stabilize (stop moving)
- **wait_for_condition()**: Wait for custom condition
- **retry_on_failure()**: Retry function on failure

### Exceptions

- **ScreenControlError**: Base exception
- **TimeoutError**: Operation timed out
- **ImageNotFoundError**: Template not found
- **RegionError**: Invalid region definition
- **TemplateLoadError**: Failed to load template

## Examples

See the `examples/` directory for comprehensive usage examples:

- `basic_usage.py`: Basic operations (screenshots, clicks, keyboard)
- `advanced_usage.py`: Advanced workflows and patterns

## Configuration Options

```python
ScreenControlConfig(
    default_delay=0.1,        # Default delay after actions
    click_delay=0.2,          # Delay after clicks
    type_delay=0.05,          # Delay between keystrokes
    move_duration=0.25,       # Duration for mouse movements
    screenshot_delay=0.0,     # Delay before screenshots
    default_timeout=10.0,     # Default timeout for waits
    default_confidence=0.8,   # Default confidence threshold
    fail_safe=True,           # PyAutoGUI fail-safe
    pause=0.1                 # PyAutoGUI pause between actions
)
```

## Best Practices

1. **Template Quality**: Use high-quality, unique templates
2. **Confidence Levels**: Start with 0.8 and adjust as needed
3. **Regions**: Use regions to speed up searches and avoid false positives
4. **Timeouts**: Set appropriate timeouts for your use case
5. **Safety Delays**: Configure delays to match application response times
6. **Error Handling**: Always handle `TimeoutError` and `ImageNotFoundError`
7. **Template Organization**: Keep templates organized in subdirectories
8. **Testing**: Use `MockImageProvider` for unit testing

## Requirements

- Python 3.7+
- pyautogui
- opencv-python
- numpy
- Pillow

## License

MIT License

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.
