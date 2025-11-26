# MHXY Bot

An automation script for MHXY (梦幻西游) game tasks, including authentication, navigation, task execution, and reward collection.

## Features

- **Authentication Management**: Handle game login and session management
- **Navigation**: Navigate through game windows and locations
- **Task Execution**: Automate various in-game tasks with priority queue
- **Reward Collection**: Automatically collect daily rewards, mail, quests, and achievements
- **Orchestration**: Coordinate all bot components with intelligent workflow management
- **Logging**: Comprehensive logging to console and file
- **Configuration**: Flexible configuration via environment variables

## Prerequisites

### System Requirements

- **Python**: 3.10 or higher
- **Operating System**: Windows, macOS, or Linux
- **Screen Resolution**: 1920x1080 (default, configurable)
- **Memory**: Minimum 4GB RAM recommended

### Platform-Specific Requirements

#### Windows
- Administrator privileges may be required for automation features
- Accessibility permissions for screen recording and input control

#### macOS
- Accessibility permissions for Terminal/IDE
  - System Preferences → Security & Privacy → Privacy → Accessibility
- Screen Recording permissions
  - System Preferences → Security & Privacy → Privacy → Screen Recording

#### Linux
- X11 or Wayland display server
- python-xlib package (automatically installed)
- May require `xdotool` for some operations: `sudo apt-get install xdotool`

## Installation

### 1. Clone the Repository

```bash
git clone <repository-url>
cd mhxy-bot
```

### 2. Create Virtual Environment (Recommended)

```bash
python -m venv venv

# On Windows
venv\Scripts\activate

# On macOS/Linux
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt

# OR for development installation with optional tools
pip install -e ".[dev]"
```

## Configuration

### 1. Create Configuration File

Copy the example environment file and edit with your credentials:

```bash
cp .env.example .env
```

### 2. Edit Configuration

Open `.env` and configure the following **required** settings:

```env
USERNAME=your_username_here
PASSWORD=your_password_here
```

### 3. Optional Configuration

Additional settings you can customize:

- **GAME_WINDOW_TITLE**: Window title to detect the game (default: "梦幻西游")
- **SCREEN_WIDTH/HEIGHT**: Your screen resolution
- **ACTION_DELAY**: Delay between actions in seconds (default: 0.5)
- **CONFIDENCE_THRESHOLD**: Image recognition confidence (0-1, default: 0.8)
- **LOG_LEVEL**: Logging verbosity (DEBUG, INFO, WARNING, ERROR, CRITICAL)

See `.env.example` for all available configuration options.

## Usage

### Basic Usage

Run the bot using the Python module:

```bash
python -m mhxy_bot
```

### Command Line Options

```bash
# Verbose logging
python -m mhxy_bot --verbose

# Dry-run mode (no actions executed)
python -m mhxy_bot --dry-run

# Custom configuration file
python -m mhxy_bot --config /path/to/.env
```

### Using as a Package

```python
from mhxy_bot.orchestration import BotOrchestrator

bot = BotOrchestrator()
bot.start()
bot.run_daily_routine()
bot.stop()
```

## Project Structure

```
mhxy-bot/
├── src/
│   └── mhxy_bot/
│       ├── __init__.py          # Package initialization
│       ├── __main__.py          # CLI entry point
│       ├── config.py            # Configuration management
│       ├── logger.py            # Logging setup
│       ├── auth.py              # Authentication module
│       ├── navigation.py        # Navigation and window management
│       ├── tasks.py             # Task execution and management
│       ├── rewards.py           # Reward collection
│       └── orchestration.py    # Main orchestrator
├── assets/                      # Image assets for recognition
├── logs/                        # Log files (auto-created)
├── screenshots/                 # Screenshot storage (auto-created)
├── .env                         # Your configuration (git-ignored)
├── .env.example                 # Example configuration
├── requirements.txt             # Python dependencies
├── pyproject.toml              # Modern Python packaging
└── README.md                    # This file
```

## Safety and Best Practices

### ⚠️ Important Safety Notes

1. **Failsafe Feature**: By default, PyAutoGUI has a failsafe where moving the mouse to the top-left corner (0,0) will abort the program. Keep this enabled during testing.

2. **Action Delays**: The bot includes configurable delays between actions to prevent detection and system overload. Adjust `ACTION_DELAY` as needed.

3. **Manual Override**: You can always manually interrupt the bot with `Ctrl+C` in the terminal.

4. **Testing**: Always test in a safe environment first with `--dry-run` mode.

5. **Window Focus**: Ensure the game window is visible and not minimized during operation.

6. **Screen Lock**: Do not lock your screen while the bot is running, as it requires screen access.

### Best Practices

- **Start Small**: Test individual modules before running full automation
- **Monitor Logs**: Check `logs/mhxy_bot.log` for detailed operation logs
- **Backup Regularly**: Keep backups of your configuration and important data
- **Update Dependencies**: Regularly update dependencies for security patches
- **Resource Management**: Close unnecessary applications to ensure smooth operation

## Development Status

**Current Version**: 0.1.0 (Alpha)

This is the initial project setup with scaffolding. Core features are defined but implementations are pending.

### Implemented
- ✅ Project structure and packaging
- ✅ Configuration management
- ✅ Logging system
- ✅ Module scaffolding
- ✅ CLI entry point

### Pending Implementation
- ⏳ Authentication logic
- ⏳ Window detection and management
- ⏳ Image recognition
- ⏳ Task automation
- ⏳ Reward collection
- ⏳ Orchestration workflow

## Troubleshooting

### Common Issues

**ImportError: No module named 'mhxy_bot'**
- Ensure you're running from the project root directory
- Verify your virtual environment is activated
- Try reinstalling: `pip install -e .`

**Configuration validation failed**
- Check that USERNAME and PASSWORD are set in `.env`
- Verify all paths in configuration exist and are writable

**Game window not found**
- Ensure the game is running and visible
- Verify GAME_WINDOW_TITLE matches your game window's title
- On Linux, try `xdotool search --name "window_title"` to test

**Permission denied errors**
- On macOS: Grant accessibility permissions
- On Windows: Run as administrator if needed
- On Linux: Check user permissions for X server access

### Getting Help

1. Check the logs in `logs/mhxy_bot.log` for detailed error messages
2. Verify your environment meets all prerequisites
3. Ensure all dependencies are correctly installed
4. Review the configuration in `.env`

## License

MIT License - See LICENSE file for details

## Disclaimer

This bot is for educational and personal use only. Use at your own risk. The authors are not responsible for any consequences resulting from the use of this software. Always comply with the game's terms of service and applicable laws.

## Contributing

Contributions are welcome! Please ensure your code:
- Follows existing code style and conventions
- Includes appropriate logging
- Updates documentation as needed
- Passes all tests (when test suite is implemented)

## Changelog

### v0.1.0 (Current)
- Initial project setup
- Core module scaffolding
- Configuration and logging systems
- CLI entry point
- Documentation
