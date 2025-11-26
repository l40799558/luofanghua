# MHXY Bot

An automation script for MHXY (梦幻西游) game tasks, featuring auto-login functionality using screen automation.

## Features

- **Auto Login**: Automated game login with template matching and retry logic
- **Game Launch**: Support for both web-based and client-based games
- **Window Management**: Automatic window detection and focusing
- **State Detection**: Intelligent detection of login states and game screens
- **Error Handling**: Comprehensive error detection and reporting
- **Retry Logic**: Configurable retry attempts with backoff delays
- **Template Matching**: High-precision image recognition for UI elements
- **Cross-Platform**: Support for Windows, macOS, and Linux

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
- `xdotool` for window management: `sudo apt-get install xdotool`
- `wmctrl` for window control: `sudo apt-get install wmctrl`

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
# Game type: "web" or "client"
GAME_TYPE=web

# Authentication (REQUIRED)
USERNAME=your_username_here
PASSWORD=your_password_here

# Game-specific settings
GAME_URL=https://game.example.com        # For web games
GAME_EXECUTABLE=/path/to/game.exe        # For client games
GAME_WINDOW_TITLE=梦幻西游                 # Window title to detect
```

### 3. Optional Configuration

Additional settings you can customize:

- **SCREEN_WIDTH/HEIGHT**: Your screen resolution
- **ACTION_DELAY**: Delay between actions in seconds (default: 0.5)
- **CONFIDENCE_THRESHOLD**: Image recognition confidence (0-1, default: 0.8)
- **LOGIN_TIMEOUT**: Time to wait for successful login (default: 60s)
- **MAX_RETRIES**: Maximum login attempts (default: 3)
- **LOG_LEVEL**: Logging verbosity (DEBUG, INFO, WARNING, ERROR, CRITICAL)

See `.env.example` for all available configuration options.

## Template Setup

The auto-login feature requires template images for UI element recognition. Follow these steps:

### 1. Capture Login Templates

Navigate to the `templates/login/` directory and capture the following templates:

#### Required Templates:
- `username_field.png` - Username input field
- `password_field.png` - Password input field
- `login_button.png` - Login/submit button
- `main_hud.png` - Main game HUD (confirms successful login)
- `character_select.png` - Character selection screen (if applicable)
- `error_dialog.png` - Login error dialog
- `captcha_dialog.png` - Captcha/verification dialog

### 2. Template Capture Guidelines

1. **High Quality Screenshots**: Use lossless PNG format
2. **Precise Cropping**: Include only the specific UI element
3. **Unique Features**: Include distinctive visual characteristics
4. **Consistent Resolution**: Capture at your game's native resolution
5. **Appropriate Size**: Keep templates between 50x50 to 300x300 pixels

### 3. Testing Templates

After capturing templates, test them:

```bash
python -m mhxy_bot login --verbose
```

The system will report which templates are loaded successfully and any issues encountered.

## Usage

### Basic Login Test

Test the auto-login functionality:

```bash
python -m mhxy_bot login
```

### Verbose Mode

Run with detailed logging:

```bash
python -m mhxy_bot login --verbose
```

### Dry Run Mode

Test without performing actual actions:

```bash
python -m mhxy_bot login --dry-run
```

### Custom Configuration

Use a custom configuration file:

```bash
python -m mhxy_bot --config /path/to/.env login
```

### Using as a Python Module

```python
from mhxy_bot import login, LoginResult

# Perform login
result: LoginResult = login()

if result.success:
    print(f"✅ Login successful! (Attempt {result.attempt_count})")
    print(f"Message: {result.message}")
else:
    print(f"❌ Login failed! (Attempt {result.attempt_count})")
    print(f"Message: {result.message}")
```

## Project Structure

```
mhxy-bot/
├── src/
│   └── mhxy_bot/
│       ├── __init__.py          # Package initialization
│       ├── __main__.py          # CLI entry point
│       ├── auth.py              # Authentication and auto-login
│       ├── config.py            # Configuration management
│       └── logger.py            # Logging setup
├── screen_control/              # Screen automation toolkit
├── templates/                   # Template images for recognition
│   ├── login/                   # Login screen templates
│   └── game/                    # In-game templates
├── assets/                      # Additional assets
├── logs/                        # Log files (auto-created)
├── screenshots/                 # Screenshot storage (auto-created)
├── .env                         # Your configuration (git-ignored)
├── .env.example                 # Example configuration
├── requirements.txt             # Python dependencies
└── README.md                    # This file
```

## Auto-Login Process

The auto-login feature follows this workflow:

1. **Game Launch**: Automatically launches the game (web or client)
2. **Window Focus**: Detects and focuses the game window
3. **State Detection**: Identifies current login state
4. **Credential Input**: Enters username and password
5. **Login Submission**: Clicks the login button
6. **Success Verification**: Confirms successful login via HUD detection
7. **Error Handling**: Handles errors, captchas, and retry logic

### Supported Login States

- **login_screen**: Initial login screen with username/password fields
- **character_select**: Character selection screen
- **in_game**: Successfully logged into the game world
- **error**: Login error dialog detected
- **captcha**: Captcha or verification required
- **unknown**: Unable to determine current state

## Safety and Best Practices

### ⚠️ Important Safety Notes

1. **Failsafe Feature**: PyAutoGUI has a failsafe where moving the mouse to the top-left corner (0,0) will abort the program
2. **Action Delays**: Configurable delays prevent detection and system overload
3. **Manual Override**: Always interrupt the bot with `Ctrl+C` if needed
4. **Template Testing**: Test templates thoroughly before automation
5. **Window Focus**: Ensure the game window is visible during operation
6. **Screen Lock**: Do not lock your screen while the bot is running

### Best Practices

- **Start Small**: Test login functionality before full automation
- **Monitor Logs**: Check `logs/mhxy_bot.log` for detailed operation logs
- **Template Quality**: Use high-quality, unique templates for reliable matching
- **Configuration**: Adjust delays and timeouts based on your system performance
- **Security**: Keep your `.env` file secure and never commit it to version control

## Troubleshooting

### Common Issues

**Template Not Found**
- Verify template files exist in `templates/login/` directory
- Check file names match exactly (case-sensitive)
- Ensure templates are in PNG format

**Login Button Not Found**
- Check confidence threshold in configuration
- Verify template quality and uniqueness
- Ensure game is at correct login screen

**Game Window Not Found**
- Verify `GAME_WINDOW_TITLE` matches your game window
- Ensure game is running and visible
- Check platform-specific window management tools

**Permission Denied Errors**
- macOS: Grant accessibility and screen recording permissions
- Windows: Run as administrator if needed
- Linux: Check X server access permissions

**Configuration Validation Failed**
- Ensure USERNAME and PASSWORD are set in `.env`
- Verify all paths exist and are writable
- Check numeric values are valid (positive numbers)

### Getting Help

1. Check the logs in `logs/mhxy_bot.log` for detailed error messages
2. Verify your environment meets all prerequisites
3. Ensure all dependencies are correctly installed
4. Review the configuration in `.env`
5. Test with `--verbose` flag for detailed output

## Development Status

**Current Version**: 0.1.0 (Alpha)

### Implemented
- ✅ Auto-login functionality with template matching
- ✅ Game launch support (web and client)
- ✅ Window detection and focusing
- ✅ State detection and verification
- ✅ Retry logic with backoff
- ✅ Error handling and reporting
- ✅ CLI interface for testing
- ✅ Configuration management
- ✅ Template system
- ✅ Cross-platform support

### Pending Implementation
- ⏳ Character selection automation
- ⏳ Captcha handling
- ⏳ Session management and refresh
- ⏳ Logout functionality
- ⏳ Full game automation features

## License

MIT License - See LICENSE file for details

## Disclaimer

This bot is for educational and personal use only. Use at your own risk. The authors are not responsible for any consequences resulting from the use of this software. Always comply with the game's terms of service and applicable laws.

## Contributing

Contributions are welcome! Please ensure your code:
- Follows existing code style and conventions
- Includes appropriate logging
- Updates documentation as needed
- Tests thoroughly before submission