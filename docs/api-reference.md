# API Documentation

This document provides detailed API documentation for the rewards automation bot.

## Core API

### Bot Class

The main orchestrator class that manages task execution and reward collection.

#### Constructor

```python
Bot(config: Optional[BotConfig] = None)
```

**Parameters:**
- `config` (Optional[BotConfig]): Configuration object. If None, uses default configuration.

**Example:**
```python
from bot import Bot, BotConfig

# With default config
bot = Bot()

# With custom config
config = BotConfig(log_level="DEBUG", min_delay=0.3)
bot = Bot(config)
```

#### Methods

##### add_task

```python
add_task(task: BaseTask) -> None
```

Add a single task to the execution queue.

**Parameters:**
- `task` (BaseTask): Task to add to the queue

**Example:**
```python
from tasks.login import LoginTask
bot.add_task(LoginTask())
```

##### add_tasks

```python
add_tasks(tasks: List[BaseTask]) -> None
```

Add multiple tasks to the execution queue.

**Parameters:**
- `tasks` (List[BaseTask]): List of tasks to add

**Example:**
```python
tasks = [LoginTask(), DailyCheckInTask()]
bot.add_tasks(tasks)
```

##### clear_tasks

```python
clear_tasks() -> None
```

Remove all tasks from the execution queue.

##### run

```python
run(include_rewards: bool = True) -> ExecutionSummary
```

Execute all tasks in the queue and optionally collect rewards.

**Parameters:**
- `include_rewards` (bool): Whether to include reward collection

**Returns:**
- `ExecutionSummary`: Summary of execution results

**Example:**
```python
summary = bot.run(include_rewards=True)
print(f"Tasks: {summary.successful_tasks}/{summary.total_tasks}")
```

##### run_full_cycle

```python
run_full_cycle(include_rewards: bool = True) -> ExecutionSummary
```

Run the complete automation cycle with default task queue.

**Parameters:**
- `include_rewards` (bool): Whether to include reward collection

**Returns:**
- `ExecutionSummary`: Summary of execution results

##### request_shutdown

```python
request_shutdown() -> None
```

Request graceful shutdown. The bot will finish the current task and stop.

##### stop

```python
stop() -> None
```

Force stop the bot immediately.

##### get_status

```python
get_status() -> Dict[str, Any]
```

Get current bot status.

**Returns:**
- `Dict[str, Any]`: Status information including running state, task counts, etc.

### BotConfig Class

Configuration class for bot settings.

#### Constructor

```python
BotConfig(
    template_dir: str = "templates",
    screenshot_dir: str = "screenshots",
    log_dir: str = "logs",
    log_level: str = "INFO",
    min_delay: float = 0.5,
    max_delay: float = 2.0,
    reward_check_interval: float = 5.0,
    max_reward_wait_time: float = 30.0,
    graceful_shutdown_timeout: float = 10.0
)
```

**Parameters:**
- `template_dir` (str): Directory containing template images
- `screenshot_dir` (str): Directory for error screenshots
- `log_dir` (str): Directory for log files
- `log_level` (str): Logging level (DEBUG, INFO, WARNING, ERROR)
- `min_delay` (float): Minimum delay between actions (seconds)
- `max_delay` (float): Maximum delay between actions (seconds)
- `reward_check_interval` (float): How often to check for rewards (seconds)
- `max_reward_wait_time` (float): Maximum time to wait for rewards (seconds)
- `graceful_shutdown_timeout` (float): Timeout for graceful shutdown (seconds)

### ExecutionSummary Class

Contains results of bot execution.

#### Attributes

```python
@dataclass
class ExecutionSummary:
    total_tasks: int
    successful_tasks: int
    failed_tasks: int
    total_rewards: int
    collected_rewards: int
    total_duration: float
    task_results: List[TaskResult]
    reward_results: List[CollectionResult]
```

## Core Components API

### TemplateMatcher Class

Handles template matching for UI element detection.

#### Constructor

```python
TemplateMatcher(template_dir: str = "templates", confidence: float = 0.8)
```

**Parameters:**
- `template_dir` (str): Directory containing template images
- `confidence` (float): Confidence threshold for template matching (0.0-1.0)

#### Methods

##### find_template

```python
find_template(template_name: str, region: Optional[Tuple[int, int, int, int]] = None) -> Optional[Tuple[int, int]]
```

Find a template on the screen.

**Parameters:**
- `template_name` (str): Name of the template file
- `region` (Optional[Tuple[int, int, int, int]]): Search region (x, y, width, height)

**Returns:**
- `Optional[Tuple[int, int]]`: Center coordinates of template or None if not found

##### find_all_templates

```python
find_all_templates(template_name: str, region: Optional[Tuple[int, int, int, int]] = None) -> List[Tuple[int, int]]
```

Find all instances of a template on the screen.

**Parameters:**
- `template_name` (str): Name of the template file
- `region` (Optional[Tuple[int, int, int, int]]): Search region (x, y, width, height)

**Returns:**
- `List[Tuple[int, int]]`: List of center coordinates for all found instances

##### wait_for_template

```python
wait_for_template(template_name: str, timeout: float = 10.0, check_interval: float = 0.5) -> Optional[Tuple[int, int]]
```

Wait for a template to appear on the screen.

**Parameters:**
- `template_name` (str): Name of the template file
- `timeout` (float): Maximum time to wait (seconds)
- `check_interval` (float): Time between checks (seconds)

**Returns:**
- `Optional[Tuple[int, int]]`: Center coordinates of template or None if timeout

##### is_template_visible

```python
is_template_visible(template_name: str, region: Optional[Tuple[int, int, int, int]] = None) -> bool
```

Check if a template is currently visible.

**Parameters:**
- `template_name` (str): Name of the template file
- `region` (Optional[Tuple[int, int, int, int]]): Search region (x, y, width, height)

**Returns:**
- `bool`: True if template is visible, False otherwise

### InputController Class

Handles mouse and keyboard input with human-like behavior.

#### Constructor

```python
InputController(min_delay: float = 0.5, max_delay: float = 2.0)
```

**Parameters:**
- `min_delay` (float): Minimum delay between actions (seconds)
- `max_delay` (float): Maximum delay between actions (seconds)

#### Methods

##### move_to

```python
move_to(x: int, y: int, duration: Optional[float] = None) -> None
```

Move mouse to specified coordinates.

**Parameters:**
- `x` (int): Target x coordinate
- `y` (int): Target y coordinate
- `duration` (Optional[float]): Movement duration (seconds)

##### click

```python
click(x: int, y: int, button: str = "left", clicks: int = 1) -> None
```

Click at specified coordinates.

**Parameters:**
- `x` (int): X coordinate
- `y` (int): Y coordinate
- `button` (str): Mouse button ('left', 'right', 'middle')
- `clicks` (int): Number of clicks

##### type_text

```python
type_text(text: str, interval: Optional[float] = None) -> None
```

Type text with human-like timing.

**Parameters:**
- `text` (str): Text to type
- `interval` (Optional[float]): Time between keystrokes (seconds)

##### press_key

```python
press_key(key: str) -> None
```

Press a single key.

**Parameters:**
- `key` (str): Key to press ('enter', 'escape', 'space', etc.)

##### hotkey

```python
hotkey(*keys: str) -> None
```

Press a combination of keys simultaneously.

**Parameters:**
- `*keys` (str): Keys to press simultaneously

##### take_screenshot

```python
take_screenshot(filename: Optional[str] = None) -> str
```

Take a screenshot.

**Parameters:**
- `filename` (Optional[str]): Filename for the screenshot

**Returns:**
- `str`: Path to the saved screenshot

## Tasks API

### BaseTask Class

Abstract base class for all automation tasks.

#### Constructor

```python
BaseTask(name: Optional[str] = None, timeout: float = 30.0)
```

**Parameters:**
- `name` (Optional[str]): Task name. If None, uses class name
- `timeout` (float): Task timeout in seconds

#### Methods

##### execute

```python
execute() -> TaskResult
```

Execute the task and return the result.

**Returns:**
- `TaskResult`: Result of task execution

##### get_name

```python
get_name() -> str
```

Get the task name.

**Returns:**
- `str`: Task name

##### wait_for_template

```python
wait_for_template(template_name: str, timeout: Optional[float] = None) -> bool
```

Wait for a template to appear.

**Parameters:**
- `template_name` (str): Name of the template to wait for
- `timeout` (Optional[float]): Timeout in seconds

**Returns:**
- `bool`: True if template appeared, False otherwise

##### click_template

```python
click_template(template_name: str, timeout: Optional[float] = None) -> bool
```

Find and click a template.

**Parameters:**
- `template_name` (str): Name of the template to click
- `timeout` (Optional[float]): Timeout in seconds

**Returns:**
- `bool`: True if template was found and clicked, False otherwise

### TaskResult Class

Contains the result of a task execution.

#### Attributes

```python
@dataclass
class TaskResult:
    success: bool
    task_name: str
    duration: float = 0.0
    error_message: Optional[str] = None
    screenshot_path: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None
```

### LoginTask Class

Task for handling user login.

#### Constructor

```python
LoginTask(username: Optional[str] = None, password: Optional[str] = None, timeout: float = 60.0)
```

**Parameters:**
- `username` (Optional[str]): Login username. If None, uses environment variable
- `password` (Optional[str]): Login password. If None, uses environment variable
- `timeout` (float): Task timeout in seconds

## Rewards API

### RewardDetector Class

Detects various types of rewards using template matching.

#### Constructor

```python
RewardDetector(template_matcher: TemplateMatcher)
```

**Parameters:**
- `template_matcher` (TemplateMatcher): Template matcher instance

#### Methods

##### detect_rewards

```python
detect_rewards() -> List[RewardInfo]
```

Scan for all available rewards on the screen.

**Returns:**
- `List[RewardInfo]`: List of detected rewards

##### wait_for_rewards

```python
wait_for_rewards(timeout: float = 30.0, check_interval: float = 1.0) -> List[RewardInfo]
```

Wait for rewards to appear on the screen.

**Parameters:**
- `timeout` (float): Maximum time to wait (seconds)
- `check_interval` (float): Time between checks (seconds)

**Returns:**
- `List[RewardInfo]`: List of detected rewards

##### is_reward_present

```python
is_reward_present(reward_type: str) -> bool
```

Check if a specific reward type is present.

**Parameters:**
- `reward_type` (str): Type of reward to check

**Returns:**
- `bool`: True if reward is present, False otherwise

### RewardCollector Class

Handles the collection of detected rewards.

#### Constructor

```python
RewardCollector(template_matcher: TemplateMatcher, screenshot_dir: str = "screenshots")
```

**Parameters:**
- `template_matcher` (TemplateMatcher): Template matcher instance
- `screenshot_dir` (str): Directory for error screenshots

#### Methods

##### collect_reward

```python
collect_reward(reward_info: RewardInfo) -> CollectionResult
```

Collect a single reward.

**Parameters:**
- `reward_info` (RewardInfo): Information about the reward to collect

**Returns:**
- `CollectionResult`: Result of collection attempt

##### collect_all_rewards

```python
collect_all_rewards(timeout: float = 60.0) -> List[CollectionResult]
```

Collect all available rewards.

**Parameters:**
- `timeout` (float): Maximum time to spend collecting rewards (seconds)

**Returns:**
- `List[CollectionResult]`: List of collection results

##### get_collection_summary

```python
get_collection_summary(results: List[CollectionResult]) -> Dict
```

Get a summary of collection results.

**Parameters:**
- `results` (List[CollectionResult]): Collection results to summarize

**Returns:**
- `Dict`: Summary statistics

### RewardInfo Class

Information about a detected reward.

#### Attributes

```python
@dataclass
class RewardInfo:
    reward_type: str
    position: Tuple[int, int]
    template_name: str
    confidence: float = 0.0
```

### CollectionResult Class

Result of a reward collection attempt.

#### Attributes

```python
@dataclass
class CollectionResult:
    success: bool
    reward_type: str
    error_message: Optional[str] = None
    screenshot_path: Optional[str] = None
    collection_time: float = 0.0
```

## Utility Functions

### run_bot

```python
run_bot(include_rewards: bool = True, config: Optional[BotConfig] = None) -> ExecutionSummary
```

Convenience function to run the bot with default settings.

**Parameters:**
- `include_rewards` (bool): Whether to include reward collection
- `config` (Optional[BotConfig]): Optional bot configuration

**Returns:**
- `ExecutionSummary`: Summary of execution results

**Example:**
```python
from bot import run_bot

# Quick usage
summary = run_bot(include_rewards=True)
print(f"Completed: {summary.successful_tasks} tasks")
```

## Error Handling

The bot provides comprehensive error handling:

### Automatic Error Recovery

- Tasks automatically retry on failure (if using RetryableTask)
- Screenshots are captured on errors
- Detailed error messages are logged

### Graceful Shutdown

- Responds to SIGINT (Ctrl+C) and SIGTERM signals
- Finishes current task before stopping
- Saves execution state and results

### Logging

All errors are logged with:
- Error message and stack trace
- Screenshot path (if available)
- Task context and metadata

## Examples

### Basic Usage

```python
from bot import run_bot

# Run with default settings
summary = run_bot(include_rewards=True)
print(f"Tasks: {summary.successful_tasks}/{summary.total_tasks}")
print(f"Rewards: {summary.collected_rewards}/{summary.total_rewards}")
```

### Custom Configuration

```python
from bot import Bot, BotConfig
from tasks.login import LoginTask

config = BotConfig(
    log_level="DEBUG",
    min_delay=0.3,
    max_delay=1.0
)

bot = Bot(config)
bot.add_task(LoginTask())
summary = bot.run(include_rewards=True)
```

### Custom Task

```python
from tasks.base import BaseTask

class MyTask(BaseTask):
    def _execute_task(self) -> bool:
        return self.click_template("my_button.png")

# Usage
bot = Bot()
bot.add_task(MyTask())
summary = bot.run()
```

### Reward Collection Only

```python
from core.template import TemplateMatcher
from rewards.collector import RewardCollector

template_matcher = TemplateMatcher()
collector = RewardCollector(template_matcher)
results = collector.collect_all_rewards()

print(f"Collected {sum(1 for r in results if r.success)} rewards")
```