"""
Setup script for the Task Navigation Engine.

This script helps set up the environment, creates necessary directories,
and provides guidance for template image preparation.
"""

import os
import sys
from pathlib import Path
import subprocess


def create_directory_structure():
    """Create the necessary directory structure."""
    
    directories = [
        "templates",
        "templates/minimap",
        "templates/ui", 
        "templates/npcs",
        "templates/items",
        "templates/locations",
        "templates/states",
        "logs",
        "screenshots"
    ]
    
    print("Creating directory structure...")
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"  Created: {directory}")
    
    print("Directory structure created successfully!")


def install_dependencies():
    """Install required Python dependencies."""
    
    print("\nInstalling dependencies...")
    
    try:
        # Check if pip is available
        subprocess.run([sys.executable, "-m", "pip", "--version"], 
                      check=True, capture_output=True)
        
        # Install requirements
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"],
                      check=True)
        
        print("Dependencies installed successfully!")
        
    except subprocess.CalledProcessError as e:
        print(f"Error installing dependencies: {e}")
        print("Please install manually: pip install -r requirements.txt")
        return False
    
    return True


def create_sample_config():
    """Create a sample configuration file."""
    
    config_content = '''{
  "confidence_threshold": 0.8,
  "log_level": "INFO",
  "log_file": "logs/navigation_engine.log",
  "enable_console": true,
  "template_base_path": "templates",
  "screenshot_on_error": true,
  "screenshot_directory": "screenshots",
  "default_retry_count": 3,
  "default_retry_delay": 1.0,
  "default_timeout": 30.0,
  "screen_capture_delay": 0.1
}'''
    
    with open("config.json", "w") as f:
        f.write(config_content)
    
    print("Sample configuration created: config.json")


def create_template_guide():
    """Create a guide for preparing template images."""
    
    guide_content = '''# Template Image Preparation Guide

## Overview
Template images are used for image recognition to identify UI elements, NPCs, items, and locations in your game.

## Template Requirements

### Image Format
- **Format**: PNG (recommended) or JPG
- **Resolution**: Same resolution as your game window
- **Quality**: High quality, no compression artifacts

### Best Practices
1. **Capture Exact Elements**: Only include the specific UI element you want to match
2. **Avoid Variable Content**: Don't include text that changes (player names, HP values, etc.)
3. **Consistent Sizing**: Use the same game resolution for all templates
4. **Clean Background**: Try to capture elements with minimal background noise
5. **Multiple Angles**: Create templates for different states if needed

## Template Categories

### Minimap Templates (`templates/minimap/`)
- Location markers
- POI icons
- Player position indicators
- Path markers

### UI Templates (`templates/ui/`)
- Buttons (accept, cancel, confirm)
- Menu items
- Status indicators
- Health/mana bars
- Skill icons
- Inventory slots

### NPC Templates (`templates/npcs/`)
- NPC portraits
- Name tags
- Interaction indicators
- Quest markers above NPCs

### Item Templates (`templates/items/`)
- Resource nodes (mining rocks, herbs, etc.)
- Item icons
- Equipment pieces
- Consumables

### Location Templates (`templates/locations/`)
- Area signs
- Building entrances
- Zone markers
- Teleport destinations

### State Templates (`templates/states/`)
- Combat UI elements
- Dialog boxes
- Quest complete notifications
- Loading screens
- Error messages

## Capturing Templates

### Manual Method
1. Set your game to windowed mode
2. Use screenshot tools (Snipping Tool, Greenshot, etc.)
3. Capture the exact element you need
4. Save as PNG in the appropriate directory

### Automated Method
Use the provided screenshot utility:
```python
from task_navigation import NavigationEngine

engine = NavigationEngine()
engine.image_recognition.save_screenshot("screenshot.png")
```

## Testing Templates

After creating templates, test them:
```python
from task_navigation import NavigationEngine

engine = NavigationEngine()
result = engine.image_recognition.find_template("templates/ui/button.png")
if result:
    print(f"Template found at {result[:2]} with confidence {result[2]}")
else:
    print("Template not found")
```

## Troubleshooting

### Low Confidence Matches
- Check if game resolution matches template resolution
- Ensure templates are captured from the same UI state
- Try different confidence thresholds (0.7-0.9)

### No Matches Found
- Verify template file paths are correct
- Check if UI elements have changed after game updates
- Ensure the game window is visible and not minimized

### False Positives
- Increase confidence threshold
- Use more specific template regions
- Add multiple verification templates

## Maintenance

### After Game Updates
- Re-capture templates if UI changes
- Test all templates after patches
- Update task definitions if needed

### Regular Checks
- Periodically test template matching
- Monitor confidence scores
- Update templates as needed
'''
    
    with open("templates/README.md", "w") as f:
        f.write(guide_content)
    
    print("Template preparation guide created: templates/README.md")


def run_system_checks():
    """Run system compatibility checks."""
    
    print("\nRunning system compatibility checks...")
    
    # Check Python version
    python_version = sys.version_info
    if python_version.major < 3 or (python_version.major == 3 and python_version.minor < 7):
        print(f"❌ Python {python_version.major}.{python_version.minor} detected")
        print("   Python 3.7+ is required")
        return False
    else:
        print(f"✅ Python {python_version.major}.{python_version.minor}.{python_version.micro}")
    
    # Check if we're on a supported platform
    import platform
    system = platform.system()
    if system in ["Windows", "Linux", "Darwin"]:
        print(f"✅ Platform: {system}")
    else:
        print(f"⚠️  Platform: {system} (may have limited support)")
    
    # Check display availability
    try:
        import pyautogui
        screen_width, screen_height = pyautogui.size()
        print(f"✅ Display detected: {screen_width}x{screen_height}")
    except Exception as e:
        print(f"❌ Display detection failed: {e}")
        print("   This may indicate a headless environment")
        return False
    
    return True


def main():
    """Main setup function."""
    
    print("=" * 60)
    print("Task Navigation Engine - Setup")
    print("=" * 60)
    
    # Run system checks
    if not run_system_checks():
        print("\n❌ System compatibility checks failed")
        print("Please resolve the issues above before continuing")
        return
    
    # Create directory structure
    create_directory_structure()
    
    # Install dependencies
    if not install_dependencies():
        print("\n❌ Dependency installation failed")
        return
    
    # Create configuration files
    create_sample_config()
    create_template_guide()
    
    print("\n" + "=" * 60)
    print("Setup Complete!")
    print("=" * 60)
    
    print("\nNext steps:")
    print("1. Review the template preparation guide: templates/README.md")
    print("2. Capture template images from your game")
    print("3. Customize task definitions in the tasks/ directory")
    print("4. Run the demo: python demo.py")
    print("5. Test with your own tasks using the navigation engine")
    
    print("\nFor help and examples, see:")
    print("- demo.py - Demonstration script")
    print("- tasks/ - Sample task definitions")
    print("- templates/README.md - Template preparation guide")
    
    print(f"\nConfiguration file created: config.json")
    print("You can modify this file to adjust engine settings.")


if __name__ == "__main__":
    main()