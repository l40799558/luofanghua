# User Guide

This guide helps users set up and run the rewards automation bot for collecting rewards automatically.

## Getting Started

### Prerequisites

- Python 3.8 or higher
- A screen resolution of at least 1024x768
- Target application/game running in windowed or fullscreen mode

### Installation

1. **Clone or Download** the bot files to your computer
2. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Create Configuration**:
   ```bash
   cp .env.example .env
   ```

4. **Edit Configuration**: Open `.env` file and add your settings

### Basic Setup

1. **Create Template Directory**:
   ```bash
   mkdir templates
   ```

2. **Add Template Images**: Add screenshots of UI elements to the `templates/` directory
   - Required templates: `login_button.png`, `claim_button.png`, `close_button.png`
   - Optional: Add specific reward dialog templates

3. **Configure Login** (if using login):
   ```env
   LOGIN_USERNAME=your_username
   LOGIN_PASSWORD=your_password
   ```

## Running the Bot

### Quick Start

The simplest way to run the bot:

```python
from bot import run_bot

# Run with default settings
summary = run_bot(include_rewards=True)
print(f"Completed: {summary.successful_tasks}/{summary.total_tasks} tasks")
print(f"Rewards: {summary.collected_rewards}/{summary.total_rewards} collected")
```

### Command Line

Run the bot directly:

```bash
python bot.py
```

Run with examples:

```bash
python examples.py basic      # Basic example
python examples.py custom     # Custom configuration
python examples.py queue      # Task queue example
python examples.py rewards    # Reward collection only
```

### Custom Configuration

Create a custom configuration:

```python
from bot import Bot, BotConfig

config = BotConfig(
    log_level="DEBUG",
    min_delay=0.3,
    max_delay=1.5,
    screenshot_dir="./my_screenshots"
)

bot = Bot(config)
summary = bot.run_full_cycle()
```

## Template Creation

### Taking Template Screenshots

1. **Open the Target Application**
2. **Navigate to the Screen** with the element you want to automate
3. **Take a Screenshot**:
   - Windows: Win + Shift + S
   - Mac: Cmd + Shift + 4
   - Or use the bot: `python -c "from core.input import InputController; InputController().take_screenshot('my_template.png')"`

4. **Crop the Image** to show only the UI element
5. **Save as PNG** in the `templates/` directory

### Required Templates

**Basic Operation:**
- `login_button.png` - Login/Sign In button
- `claim_button.png` - Claim/Collect button
- `close_button.png` - Close/X button

**Reward Detection:**
- `completion_dialog.png` - Task completion dialog
- `daily_reward_dialog.png` - Daily reward popup
- `achievement_unlocked.png` - Achievement notification

**Navigation:**
- `main_menu_button.png` - Main menu button
- `settings_button.png` - Settings button
- `back_button.png` - Back navigation

### Template Tips

✅ **Good Templates:**
- Simple, distinctive shapes
- Consistent colors and design
- No changing text or numbers
- Clear, high-quality images

❌ **Bad Templates:**
- Contains dynamic text (scores, timers)
- Low resolution or blurry
- Too complex or detailed
- Similar to other UI elements

## Configuration Options

### Bot Behavior

```env
# Delays between actions (seconds)
BOT_DELAY_MIN=0.5
BOT_DELAY_MAX=2.0

# Template matching confidence (0.0-1.0)
TEMPLATE_CONFIDENCE=0.8

# Logging level (DEBUG, INFO, WARNING, ERROR)
LOG_LEVEL=INFO
```

### Directories

```env
# Where to find template images
TEMPLATE_DIR=./templates

# Where to save screenshots
SCREENSHOT_DIR=./screenshots

# Where to save log files
LOG_DIR=./logs
```

### Reward Collection

```env
# How often to check for rewards (seconds)
REWARD_CHECK_INTERVAL=5.0

# Maximum time to wait for rewards (seconds)
MAX_REWARD_WAIT_TIME=30.0
```

### Login Credentials

```env
# For applications requiring login
LOGIN_USERNAME=your_username
LOGIN_PASSWORD=your_password
```

## Common Use Cases

### Daily Reward Collection

Automatically collect daily login rewards:

```python
from bot import Bot
from tasks.login import LoginTask

bot = Bot()
bot.add_task(LoginTask())
summary = bot.run_full_cycle()
```

### Task Automation with Reward Collection

Complete specific tasks and collect rewards:

```python
from bot import Bot
from tasks.login import LoginTask
from examples import CustomNavigationTask, DailyCheckInTask

bot = Bot()
bot.add_task(LoginTask())
bot.add_task(CustomNavigationTask("daily_quests"))
bot.add_task(DailyCheckInTask())
summary = bot.run(include_rewards=True)
```

### Reward Collection Only

Just collect available rewards without running tasks:

```python
from rewards.collector import RewardCollector
from core.template import TemplateMatcher

template_matcher = TemplateMatcher()
collector = RewardCollector(template_matcher)
results = collector.collect_all_rewards()

print(f"Collected {sum(1 for r in results if r.success)} rewards")
```

## Troubleshooting

### Template Not Found

**Problem**: Bot can't find UI elements

**Solutions**:
1. Check template file names match exactly
2. Verify templates are in the correct directory
3. Lower the confidence setting: `TEMPLATE_CONFIDENCE=0.7`
4. Retake templates with current UI
5. Check if UI has changed after updates

### Click Not Working

**Problem**: Bot clicks but nothing happens

**Solutions**:
1. Increase delays: `BOT_DELAY_MAX=3.0`
2. Check if application window is active
3. Verify coordinates are correct
4. Try running as administrator
5. Check if UI is responsive

### Login Fails

**Problem**: Login task doesn't work

**Solutions**:
1. Verify credentials in `.env` file
2. Check login screen templates
3. Ensure login screen is visible
4. Try manual login once first
5. Check for captcha or 2FA requirements

### Rewards Not Detected

**Problem**: Bot doesn't see available rewards

**Solutions**:
1. Add templates for specific reward dialogs
2. Lower confidence setting
3. Check if rewards are actually visible
4. Wait longer for rewards to appear
5. Check for different reward types

### Performance Issues

**Problem**: Bot runs slowly

**Solutions**:
1. Reduce search regions in templates
2. Increase confidence to reduce false matches
3. Use smaller template images
4. Reduce check frequency
5. Close unnecessary applications

## Advanced Usage

### Custom Task Queues

Define specific sequences of tasks:

```python
from bot import Bot
from tasks.login import LoginTask
from examples import CustomNavigationTask, DailyCheckInTask

# Morning routine
morning_tasks = [
    LoginTask(),
    CustomNavigationTask("daily_quests"),
    DailyCheckInTask(),
    CustomNavigationTask("events"),
]

bot = Bot()
bot.add_tasks(morning_tasks)
summary = bot.run()
```

### Conditional Execution

Run tasks only when conditions are met:

```python
from examples import ConditionalRewardTask

bot = Bot()
bot.add_task(LoginTask())
bot.add_task(ConditionalRewardTask())  # Only runs if rewards available
summary = bot.run()
```

### Error Recovery

Handle errors gracefully:

```python
from bot import Bot
from tasks.base import RetryableTask

class RobustTask(RetryableTask):
    def __init__(self):
        super().__init__("Robust Task", max_retries=3)
    
    def _execute_task(self) -> bool:
        # Task logic that might fail
        return self.click_template("unreliable_button.png")

bot = Bot()
bot.add_task(RobustTask())
summary = bot.run()
```

## Safety and Best Practices

### Security

1. **Never share** your `.env` file with credentials
2. **Use strong, unique passwords** for accounts
3. **Keep the bot updated** with latest security patches
4. **Run in a secure environment** you trust

### Usage Guidelines

1. **Test thoroughly** before running unattended
2. **Monitor the bot** when first using it
3. **Take breaks** to avoid overuse
4. **Respect terms of service** of target applications
5. **Don't use for malicious purposes**

### Performance Tips

1. **Use appropriate delays** to avoid overwhelming the application
2. **Optimize templates** for faster matching
3. **Monitor resource usage** (CPU, memory)
4. **Close unnecessary applications** while bot is running
5. **Use appropriate screen resolution**

## Getting Help

### Check Logs

When something goes wrong, check the log files:

```bash
# View recent logs
tail -f logs/bot.log

# View error logs
tail -f logs/errors.log
```

### Debug Mode

Enable debug logging for more information:

```python
config = BotConfig(log_level="DEBUG")
bot = Bot(config)
```

### Screenshots

The bot automatically takes screenshots on errors. Check the `screenshots/` directory for debug images.

### Common Error Messages

- **"Template not found"**: Check template files and confidence settings
- **"Task timeout"**: Increase timeout values or check UI responsiveness
- **"Login failed"**: Verify credentials and login screen templates
- **"No rewards detected"**: Add reward templates or check if rewards are available

## FAQ

**Q: Can the bot work with any application?**
A: The bot works with any application that has consistent visual UI elements. You need to create templates for the specific application.

**Q: How accurate is template matching?**
A: Template matching is very accurate when templates are good and confidence is set appropriately. Typical accuracy is 95%+.

**Q: Can the bot run multiple accounts?**
A: Yes, you can create multiple configurations or modify the login task to switch between accounts.

**Q: What if the application UI changes?**
A: You'll need to update the template images to match the new UI.

**Q: Is the bot safe to use?**
A: The bot is safe when used responsibly. It only simulates mouse and keyboard input and doesn't modify any files.

**Q: Can I run the bot on a schedule?**
A: Yes, you can use system schedulers (cron, Task Scheduler) to run the bot automatically.

**Q: How do I stop the bot?**
A: Press Ctrl+C to gracefully stop the bot. It will finish the current task and shut down safely.