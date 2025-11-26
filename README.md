# Rewards Automation Bot

A Python automation bot that detects completion dialogs and automatically clicks through reward collection screens using template matching. The bot includes login, navigation, task execution, and reward claiming orchestrated through a full-cycle automation flow.

## Features

- **Template Matching**: Uses OpenCV for robust UI element detection
- **Rewards Module**: Automatically detects and collects rewards from completion dialogs
- **Orchestrator**: Full-cycle automation with configurable task queues
- **Error Handling**: Graceful shutdown with screenshot-on-error functionality
- **Logging**: Comprehensive logging with summary reports
- **Extensible**: Easy to add new tasks and reward types

## Installation

1. Clone the repository
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Quick Start

```python
from bot import Bot

# Create and run the bot
bot = Bot()
bot.run_full_cycle()
```

## Configuration

Create a `.env` file with your settings:

```env
# Bot configuration
BOT_DELAY_MIN=0.5
BOT_DELAY_MAX=2.0
SCREENSHOT_DIR=./screenshots
TEMPLATE_DIR=./templates

# Game/app specific settings
LOGIN_USERNAME=your_username
LOGIN_PASSWORD=your_password
```

## Project Structure

```
├── bot.py              # Main orchestrator
├── rewards/            # Rewards module
│   ├── __init__.py
│   ├── detector.py     # Reward detection
│   └── collector.py    # Reward collection
├── core/               # Core functionality
│   ├── __init__.py
│   ├── template.py     # Template matching
│   ├── input.py        # Input handling
│   └── logger.py       # Logging utilities
├── tasks/              # Task definitions
│   ├── __init__.py
│   ├── base.py         # Base task class
│   └── login.py        # Login task
├── templates/          # Template images
├── screenshots/        # Error screenshots
└── docs/              # Documentation
```

## Running the Bot

### Basic Usage

```python
from bot import Bot

# Run with default configuration
bot = Bot()
bot.run_full_cycle()
```

### Custom Task Queue

```python
from bot import Bot
from tasks.login import LoginTask
from tasks.custom import CustomTask

bot = Bot()

# Define custom task queue
tasks = [
    LoginTask(),
    CustomTask(param1="value1"),
    # Add more tasks...
]

bot.run_tasks(tasks)
```

## Extending the Bot

### Adding New Tasks

1. Create a new task class inheriting from `BaseTask`:

```python
from tasks.base import BaseTask

class MyCustomTask(BaseTask):
    def __init__(self, custom_param=None):
        super().__init__()
        self.custom_param = custom_param
    
    def execute(self) -> bool:
        # Your task logic here
        return True
    
    def get_name(self) -> str:
        return "My Custom Task"
```

2. Register the task in the task queue.

### Adding New Reward Types

1. Create template images for the reward UI elements
2. Add detection logic in `rewards/detector.py`
3. Implement collection logic in `rewards/collector.py`

## Template Images

Place template images in the `templates/` directory. The bot uses these images for UI element detection:

- `login_button.png` - Login button
- `reward_dialog.png` - Reward completion dialog
- `claim_button.png` - Claim reward button
- `close_button.png` - Close dialog button

## Error Handling

The bot includes comprehensive error handling:

- Automatic screenshot capture on errors
- Graceful shutdown handling
- Detailed error logging
- Recovery attempts where possible

## Logging

The bot uses structured logging with multiple levels:

- Task execution progress
- Reward detection and collection
- Error details with screenshots
- Summary reports

## Contributing

1. Fork the repository
2. Create a feature branch
3. Add your changes
4. Update documentation
5. Submit a pull request

## License

MIT License - see LICENSE file for details.