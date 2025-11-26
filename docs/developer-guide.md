# Developer Guide

This guide provides detailed information for developers who want to extend or modify the rewards automation bot.

## Architecture Overview

The bot is built with a modular architecture consisting of several key components:

### Core Components

- **TemplateMatcher**: Handles UI element detection using OpenCV template matching
- **InputController**: Manages mouse and keyboard input with human-like behavior
- **Logger**: Provides structured logging with multiple output formats
- **BaseTask**: Abstract base class for all automation tasks

### Rewards Module

- **RewardDetector**: Detects various types of rewards using template matching
- **RewardCollector**: Handles the collection of detected rewards
- **RewardInfo**: Data class containing reward information

### Tasks Module

- **LoginTask**: Handles user authentication
- **BaseTask**: Foundation for creating custom tasks
- **RetryableTask**: Task with automatic retry functionality
- **ConditionalTask**: Task that executes only when conditions are met

### Orchestrator

- **Bot**: Main orchestrator that manages task execution and reward collection
- **BotConfig**: Configuration management
- **ExecutionSummary**: Results tracking and reporting

## Creating Custom Tasks

### Basic Task

Create a new task by inheriting from `BaseTask`:

```python
from tasks.base import BaseTask, TaskResult

class MyCustomTask(BaseTask):
    def __init__(self, custom_param=None, timeout=30.0):
        super().__init__("My Custom Task", timeout)
        self.custom_param = custom_param
    
    def _execute_task(self) -> bool:
        # Your task logic here
        return True
    
    def _get_metadata(self) -> Optional[dict]:
        return {
            "custom_param": self.custom_param
        }
```

### Retryable Task

For tasks that might fail intermittently:

```python
from tasks.base import RetryableTask

class UnreliableTask(RetryableTask):
    def __init__(self, max_retries=3):
        super().__init__("Unreliable Task", timeout=30.0, max_retries=max_retries)
    
    def _execute_task(self) -> bool:
        # Task logic that might fail
        return random.choice([True, False])
```

### Conditional Task

For tasks that should only run under certain conditions:

```python
from tasks.base import ConditionalTask

class ConditionalTask(ConditionalTask):
    def _should_execute(self) -> bool:
        # Return True if task should execute
        return self.is_template_visible("special_condition.png")
    
    def _execute_task(self) -> bool:
        # Task logic
        return True
```

## Adding New Reward Types

### 1. Create Template Images

Add template images to the `templates/` directory:
- `my_reward_dialog.png` - Main reward dialog
- `claim_my_reward.png` - Claim button for the reward

### 2. Update Reward Detector

Add the new reward type to `rewards/detector.py`:

```python
self.reward_templates["my_reward"] = {
    "template": "my_reward_dialog.png",
    "follow_up_templates": ["claim_my_reward.png", "close_button.png"],
    "description": "My custom reward"
}
```

### 3. Implement Collection Strategy

Add a collection method in `rewards/collector.py`:

```python
def _collect_my_reward(self, reward_info: RewardInfo) -> bool:
    """Collect my custom reward."""
    self.input_controller.click(*reward_info.position)
    time.sleep(0.5)
    
    # Look for claim button
    claim_position = self._find_button(["claim_my_reward.png"])
    if claim_position:
        self.input_controller.click(*claim_position)
        time.sleep(1.0)
        return True
    
    return False

# Register the strategy
self.collection_strategies["my_reward"] = self._collect_my_reward
```

## Template Matching

### Template Creation Guidelines

1. **Capture High-Quality Images**: Use screenshots from the target application
2. **Consistent Sizing**: Templates should be cropped to the exact UI element
3. **Avoid Dynamic Content**: Don't include text that changes (numbers, timers)
4. **Multiple Variants**: Create templates for different states if needed

### Template Matching Configuration

Adjust template matching settings in `BotConfig`:

```python
config = BotConfig(
    template_confidence=0.8,  # Higher = more strict matching
    template_dir="./custom_templates"
)
```

### Advanced Template Usage

```python
# Find all instances of a template
positions = template_matcher.find_all_templates("button.png")

# Wait for template with custom timeout
position = template_matcher.wait_for_template("loading.png", timeout=30.0)

# Search in specific region
region = (100, 100, 400, 300)  # x, y, width, height
position = template_matcher.find_template("button.png", region=region)
```

## Input Control

### Human-like Behavior

The `InputController` automatically adds random delays and smooth movements:

```python
input_controller = InputController(
    min_delay=0.5,    # Minimum delay between actions
    max_delay=2.0     # Maximum delay between actions
)
```

### Custom Input Actions

```python
# Click with custom duration
input_controller.click(x, y, duration=0.5)

# Drag and drop
input_controller.drag(start_x, start_y, end_x, end_y)

# Type with custom timing
input_controller.type_text("Hello", interval=0.1)

# Keyboard shortcuts
input_controller.hotkey('ctrl', 'c')
```

## Error Handling

### Screenshot on Error

Tasks automatically capture screenshots on failure:

```python
def _execute_task(self) -> bool:
    try:
        # Task logic
        return True
    except Exception as e:
        # Screenshot automatically captured by BaseTask
        return False
```

### Custom Error Handling

```python
def _execute_task(self) -> bool:
    if not self.click_template("important_button.png"):
        # Take custom screenshot
        screenshot_path = self.input_controller.take_screenshot("custom_error.png")
        logger.error(f"Custom error screenshot: {screenshot_path}")
        return False
    return True
```

## Logging

### Log Levels

Configure logging in `BotConfig`:

```python
config = BotConfig(
    log_level="DEBUG",  # DEBUG, INFO, WARNING, ERROR
    log_dir="./custom_logs"
)
```

### Custom Logging

```python
from core.logger import get_logger

logger = get_logger()

# Use standard logging methods
logger.info("Task started")
logger.warning("Potential issue detected")
logger.error("Error occurred")

# Use specialized logging methods
logger.log_task_start("My Task")
logger.log_reward_detected("daily_bonus", (100, 200))
logger.log_reward_collected("daily_bonus")
```

## Configuration

### Environment Variables

Create a `.env` file:

```env
# Bot settings
BOT_DELAY_MIN=0.5
BOT_DELAY_MAX=2.0
TEMPLATE_CONFIDENCE=0.8
LOG_LEVEL=INFO

# Credentials
LOGIN_USERNAME=myuser
LOGIN_PASSWORD=mypass

# Paths
TEMPLATE_DIR=./templates
SCREENSHOT_DIR=./screenshots
```

### Programmatic Configuration

```python
config = BotConfig(
    template_dir="./my_templates",
    screenshot_dir="./my_screenshots",
    log_dir="./my_logs",
    log_level="DEBUG",
    min_delay=0.3,
    max_delay=1.0,
    reward_check_interval=3.0,
    max_reward_wait_time=60.0
)

bot = Bot(config)
```

## Testing

### Unit Testing Tasks

```python
import unittest
from tasks.my_task import MyCustomTask

class TestMyCustomTask(unittest.TestCase):
    def setUp(self):
        self.task = MyCustomTask()
    
    def test_task_execution(self):
        result = self.task.execute()
        self.assertTrue(result.success)
    
    def test_task_metadata(self):
        metadata = self.task._get_metadata()
        self.assertIsNotNone(metadata)
```

### Integration Testing

```python
def test_full_cycle():
    bot = Bot()
    summary = bot.run_full_cycle()
    
    assert summary.total_tasks > 0
    assert summary.successful_tasks >= 0
    assert summary.total_duration > 0
```

## Performance Optimization

### Template Matching Optimization

1. **Use Appropriate Confidence**: Higher confidence = more accurate but slower
2. **Limit Search Regions**: Search in specific areas when possible
3. **Cache Templates**: Templates are cached automatically
4. **Optimize Template Size**: Smaller templates match faster

### Memory Management

```python
# Clear task queue when done
bot.clear_tasks()

# Cleanup components
del bot.template_matcher
del bot.input_controller
```

## Troubleshooting

### Common Issues

1. **Template Not Found**: Check template path and confidence level
2. **Click Not Working**: Verify coordinates and UI responsiveness
3. **Login Fails**: Check credentials and UI element detection
4. **Rewards Not Detected**: Ensure templates match current UI

### Debug Mode

Enable debug logging for detailed information:

```python
config = BotConfig(log_level="DEBUG")
bot = Bot(config)
```

### Manual Testing

Use the input controller for manual testing:

```python
from core.input import InputController

input = InputController()
input.take_screenshot("test.png")
input.click(100, 200)
input.type_text("test")
```

## Best Practices

1. **Use Descriptive Names**: Make task and template names meaningful
2. **Handle Timeouts**: Always use appropriate timeouts
3. **Log Appropriately**: Log important events and errors
4. **Test Templates**: Verify templates work with current UI
5. **Graceful Degradation**: Handle failures gracefully
6. **Document Changes**: Update documentation when adding features
7. **Version Control**: Commit template images with code changes
8. **Configuration Management**: Use environment variables for settings