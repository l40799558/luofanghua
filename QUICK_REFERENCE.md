# Screen Control Toolkit - Quick Reference

## Installation
```bash
pip install -r requirements.txt
```

## Import
```python
from screen_control import (
    ScreenController,
    TemplateLoader,
    Region,
    find_template,
    wait_for_image,
    ScreenControlConfig,
)
```

## Common Operations

### Screenshot
```python
controller = ScreenController()
screenshot = controller.capture_screenshot()
region_screenshot = controller.capture_screenshot(Region(0, 0, 800, 600))
```

### Mouse Control
```python
controller.click_at(x, y)
controller.double_click_at(x, y)
controller.right_click_at(x, y)
controller.drag_to(start_x, start_y, end_x, end_y)
controller.move_to(x, y)
controller.scroll(clicks=5)  # positive = up, negative = down
```

### Keyboard
```python
controller.type_text("Hello, World!")
controller.press_key("enter")
controller.hotkey("ctrl", "c")
```

### Template Matching
```python
loader = TemplateLoader("templates")
template = loader.load("buttons/ok.png")

# Find template
result = find_template(template, confidence=0.8)
print(result.center)  # (x, y)

# Find all occurrences
results = find_all_templates(template, confidence=0.8, max_matches=5)
```

### Wait Operations
```python
# Wait for image to appear
result = wait_for_image(template, timeout=10, confidence=0.8)

# Wait for image to disappear
wait_for_image_to_disappear(template, timeout=30)

# Wait for stable position (animations)
result = wait_until_stable(template, stable_duration=1.0)

# Custom condition
wait_for_condition(lambda: check_something(), timeout=10)
```

### Regions
```python
# Define region
region = Region(x=100, y=100, width=800, height=600)

# Region properties
center = region.center
top_left = region.top_left

# Search in region
result = find_template(template, region=region)
```

### Configuration
```python
config = ScreenControlConfig(
    click_delay=0.2,
    type_delay=0.05,
    default_timeout=10.0,
    default_confidence=0.8,
    fail_safe=True
)
controller = ScreenController(config=config)
```

### Combined Operations
```python
# Find and click
result = controller.click_template(template, confidence=0.8)

# Wait and click
result = wait_for_image(template, timeout=10)
controller.click_at(*result.center)
```

### Error Handling
```python
from screen_control import TimeoutError, ImageNotFoundError

try:
    result = wait_for_image(template, timeout=5)
    controller.click_at(*result.center)
except TimeoutError as e:
    print(f"Image didn't appear: {e}")
except ImageNotFoundError as e:
    print(f"Image not found: {e}")
```

### Testing
```python
from screen_control import MockImageProvider
import numpy as np

# Create mock for testing
mock_image = np.zeros((1080, 1920, 3), dtype=np.uint8)
provider = MockImageProvider(mock_image)
controller = ScreenController(image_provider=provider)
```

## Template Organization
```
templates/
├── buttons/
│   ├── ok.png
│   └── cancel.png
├── icons/
│   └── search.png
└── dialogs/
    └── confirmation.png
```

## Useful Patterns

### Retry Pattern
```python
from screen_control.wait import retry_on_failure

def unreliable_operation():
    controller.click_at(500, 300)
    return True

result = retry_on_failure(
    unreliable_operation,
    max_attempts=3,
    retry_delay=1.0
)
```

### Multi-step Workflow
```python
# Wait for app
wait_for_image(app_icon, timeout=30)

# Click button
button_result = wait_for_image(button, timeout=10)
controller.click_at(*button_result.center)

# Fill form
controller.type_text("input data")
controller.press_key("tab")
controller.type_text("more data")

# Submit
submit_result = wait_for_image(submit_button, timeout=5)
controller.click_at(*submit_result.center)

# Wait for completion
wait_for_image_to_disappear(loading_spinner, timeout=60)
```

## Tips

1. **Use regions** for faster searching and fewer false positives
2. **Cache templates** by using TemplateLoader with use_cache=True
3. **Start with 0.8 confidence** and adjust based on results
4. **Handle timeouts** - always wrap wait operations in try-except
5. **Use MockImageProvider** for unit testing
6. **Organize templates** in subdirectories by category
7. **Add safety delays** for slow applications via config
8. **Wait for stability** when dealing with animations
9. **Use fail_safe** during development (move mouse to corner to abort)
10. **Test on target resolution** - templates are resolution-dependent

## Common Issues

### Template Not Found
- Check confidence threshold (try lowering it)
- Verify template was captured at correct resolution
- Use grayscale matching if colors vary
- Check if element is within search region

### Timeout Errors
- Increase timeout value
- Check if element actually appears
- Verify application responsiveness
- Add delays before operations

### False Matches
- Increase confidence threshold
- Make template more specific
- Use regions to limit search area
- Include more context in template

## Performance Optimization

```python
# Preload templates
loader = TemplateLoader("templates")
loader.preload(["button1.png", "button2.png", "button3.png"])

# Use regions
header = Region(0, 0, 1920, 100)
result = find_template(template, region=header)

# Adjust check intervals
wait_for_image(template, check_interval=1.0)  # Check less frequently
```
