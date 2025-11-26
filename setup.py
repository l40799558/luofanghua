#!/usr/bin/env python3
"""
Setup script for the rewards automation bot.
This script helps users set up the bot for first-time use.
"""

import os
import sys
import shutil
from pathlib import Path


def create_directories():
    """Create necessary directories."""
    directories = [
        "templates",
        "screenshots", 
        "logs",
        "docs"
    ]
    
    print("Creating directories...")
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"  ✓ Created {directory}/")


def setup_env_file():
    """Set up the .env file from example."""
    env_example = Path(".env.example")
    env_file = Path(".env")
    
    if env_file.exists():
        print("  ✓ .env file already exists")
        return
    
    if env_example.exists():
        shutil.copy(env_example, env_file)
        print("  ✓ Created .env from .env.example")
        print("    Please edit .env with your settings")
    else:
        print("  ⚠ .env.example not found, creating basic .env")
        with open(env_file, "w") as f:
            f.write("""# Bot Configuration
# Copy this file and update with your settings

# Bot Behavior
BOT_DELAY_MIN=0.5
BOT_DELAY_MAX=2.0
SCREENSHOT_DIR=./screenshots
TEMPLATE_DIR=./templates
LOG_DIR=./logs
LOG_LEVEL=INFO

# Reward Collection
REWARD_CHECK_INTERVAL=5.0
MAX_REWARD_WAIT_TIME=30.0

# Login Credentials (if using LoginTask)
LOGIN_USERNAME=your_username_here
LOGIN_PASSWORD=your_password_here

# Template Matching
TEMPLATE_CONFIDENCE=0.8
""")
        print("  ✓ Created basic .env file")


def check_dependencies():
    """Check if required dependencies are installed."""
    print("Checking dependencies...")
    
    required_packages = [
        "cv2",
        "numpy", 
        "PIL",
        "pyautogui",
        "pynput",
        "loguru",
        "pydantic"
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
            print(f"  ✓ {package}")
        except ImportError:
            missing_packages.append(package)
            print(f"  ✗ {package} (missing)")
    
    if missing_packages:
        print(f"\nMissing packages: {', '.join(missing_packages)}")
        print("Install with: pip install -r requirements.txt")
        return False
    else:
        print("  ✓ All dependencies installed")
        return True


def create_sample_templates():
    """Create sample template files with instructions."""
    template_dir = Path("templates")
    
    sample_templates = {
        "README.md": """# Template Images

This directory contains template images for UI element detection.

## Required Templates

Add the following template images for full functionality:

### Basic Templates
- `login_button.png` - Login/Sign In button
- `claim_button.png` - Claim/Collect reward button  
- `close_button.png` - Close/X button
- `continue_button.png` - Continue/Next button

### Reward Templates
- `completion_dialog.png` - Task completion dialog
- `daily_reward_dialog.png` - Daily reward popup
- `achievement_unlocked.png` - Achievement notification
- `level_up_dialog.png` - Level up dialog
- `gift_box_dialog.png` - Gift box dialog

### Navigation Templates
- `main_menu_button.png` - Main menu button
- `settings_button.png` - Settings button
- `back_button.png` - Back navigation button

## Creating Templates

1. Take a screenshot of the UI element
2. Crop to show only the element
3. Save as PNG with descriptive name
4. Test with: python demo.py (option 4)

## Tips

- Use high-quality screenshots
- Crop tightly around the element
- Avoid including dynamic text (numbers, timers)
- Test templates after application updates
""",
        
        "placeholder.png": """iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="""
    }
    
    print("Creating sample template files...")
    for filename, content in sample_templates.items():
        file_path = template_dir / filename
        if not file_path.exists():
            if filename.endswith(".md"):
                with open(file_path, "w") as f:
                    f.write(content)
            else:
                # Create a minimal 1x1 transparent PNG
                import base64
                with open(file_path, "wb") as f:
                    f.write(base64.b64decode(content))
            print(f"  ✓ Created {filename}")


def check_permissions():
    """Check if the script has necessary permissions."""
    print("Checking permissions...")
    
    # Check if we can write to current directory
    test_file = Path(".permission_test")
    try:
        test_file.touch()
        test_file.unlink()
        print("  ✓ Write permissions OK")
        return True
    except PermissionError:
        print("  ✗ No write permissions in current directory")
        return False


def main():
    """Main setup function."""
    print("=" * 60)
    print("REWARDS AUTOMATION BOT - SETUP")
    print("=" * 60)
    print()
    
    # Check permissions first
    if not check_permissions():
        print("\n❌ Setup failed: Insufficient permissions")
        print("Please run in a directory where you have write access")
        return 1
    
    # Create directories
    create_directories()
    
    # Setup environment file
    setup_env_file()
    
    # Create sample templates
    create_sample_templates()
    
    # Check dependencies
    deps_ok = check_dependencies()
    
    print("\n" + "=" * 60)
    print("SETUP SUMMARY")
    print("=" * 60)
    
    if deps_ok:
        print("✅ Setup completed successfully!")
        print()
        print("Next steps:")
        print("1. Edit .env file with your settings")
        print("2. Add template images to templates/ directory")
        print("3. Test templates with: python demo.py (option 4)")
        print("4. Run the bot with: python demo.py (option 1)")
        print()
        print("For help:")
        print("- Read docs/user-guide.md")
        print("- Run: python demo.py")
        print("- Check examples.py for usage examples")
        return 0
    else:
        print("⚠️  Setup completed with issues")
        print()
        print("Missing dependencies detected.")
        print("Install with: pip install -r requirements.txt")
        print("Then run setup again.")
        return 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\nSetup interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\nSetup failed with error: {e}")
        sys.exit(1)