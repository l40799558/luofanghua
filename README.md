# Task Navigation Engine

A modular Python system for automating game tasks using image recognition, pathing helpers, and state detection. This engine accepts task descriptors (JSON/YAML) describing target NPCs/locations and required steps, then executes them using image recognition for mini-map clicks, teleport buttons, or menu navigation.

## Features

- **Image Recognition**: Template matching with OpenCV for reliable UI element detection
- **State Detection**: Confirm arrival at locations and detect game states
- **Action Hooks**: Chained toolkit commands for interactions, battles, and resource gathering
- **Error Recovery**: Retry mechanisms and alternative strategies for failed operations
- **Modular Design**: Extensible architecture for new tasks and game types
- **Comprehensive Logging**: Detailed execution tracking and debugging information
- **JSON/YAML Support**: Flexible task descriptor formats

## Quick Start

### Installation

```bash
# Clone or download the project
cd task-navigation-engine

# Run setup script
python setup.py

# Or manually install dependencies
pip install -r requirements.txt
```

### Basic Usage

```python
from task_navigation import NavigationEngine

# Initialize the engine
engine = NavigationEngine()

# Load a task from file
task_data = engine.load_task("tasks/resource_gathering.json")

# Execute the task
success = engine.execute_task(task_data)
print(f"Task {'completed' if success else 'failed'}")
```

### Running the Demo

```bash
python demo.py
```

## Architecture

### Core Components

- **NavigationEngine**: Main coordinator that orchestrates task execution
- **ImageRecognition**: Template matching and screen capture functionality
- **StateDetector**: Validates locations and detects game states
- **TaskParser**: Parses and validates JSON/YAML task descriptors
- **ActionHooks**: Manages task-specific actions and interactions
- **ErrorRecovery**: Handles failures with retry and alternative strategies
- **TaskLogger**: Comprehensive logging and execution tracking

### Task Structure

Tasks are defined as JSON or YAML files with the following structure:

```json
{
  "name": "Task Name",
  "description": "Task description",
  "retry_count": 3,
  "timeout": 300.0,
  "enabled": true,
  "steps": [
    {
      "name": "Step Name",
      "type": "navigate|click|wait|action|teleport|delay",
      "parameters": "...",
      "retry_count": 3,
      "timeout": 10.0
    }
  ]
}
```

## Step Types

### Navigate
Navigate to a specific location using various methods:

```json
{
  "type": "navigate",
  "target": "location_name",
  "method": "auto|minimap|template_click",
  "template": "path/to/template.png",
  "confirm_arrival": true,
  "arrival_timeout": 15.0
}
```

### Click
Click on UI elements or targets:

```json
{
  "type": "click",
  "template": "templates/ui/button.png",
  "button": "left",
  "clicks": 1,
  "offset": [0, 0],
  "wait_after": 0.5
}
```

### Wait
Wait for specific conditions:

```json
{
  "type": "wait",
  "condition": {
    "type": "state|location|template",
    "name": "condition_name"
  },
  "timeout": 10.0,
  "check_interval": 0.5
}
```

### Action
Execute predefined action hooks:

```json
{
  "type": "action",
  "name": "gather_resource",
  "parameters": {
    "resource_template": "templates/items/ore.png",
    "gather_time": 3.0
  }
}
```

### Teleport
Handle teleportation and fast travel:

```json
{
  "type": "teleport",
  "destination": "city_name",
  "method": "menu|skill",
  "wait_time": 3.0,
  "location_templates": ["templates/locations/city.png"]
}
```

## Template Images

Template images are essential for image recognition. Place them in organized directories:

```
templates/
├── minimap/          # Minimap icons and locations
├── ui/              # User interface elements
├── npcs/            # NPC portraits and indicators
├── items/           # Item and resource icons
├── locations/       # Location markers and signs
└── states/          # State detection templates
```

## Configuration

Create a `config.json` file to customize engine behavior:

```json
{
  "confidence_threshold": 0.8,
  "log_level": "INFO",
  "log_file": "logs/navigation_engine.log",
  "template_base_path": "templates",
  "default_retry_count": 3,
  "default_timeout": 30.0
}
```

## Error Recovery

The engine includes sophisticated error recovery:

- **Retry Logic**: Configurable retry attempts with exponential backoff
- **Alternative Actions**: Fallback strategies when primary methods fail
- **Skip Mechanism**: Option to skip non-critical failed steps
- **Abort Strategy**: Graceful task termination on critical failures

## Custom Hooks

Extend functionality with custom action hooks:

```python
def custom_action(**kwargs):
    # Your custom logic here
    return True

engine.register_action_hook("custom_action", custom_action)
```

## Sample Tasks

The project includes several sample task definitions:

- **Resource Gathering**: Automated mining/herb gathering
- **Quest Completion**: Dialog interactions and quest turn-ins
- **Battle Training**: Combat automation and skill usage
- **Teleport Navigation**: Fast travel and location hopping

## Logging

Comprehensive logging provides detailed execution tracking:

- Task start/end times and duration
- Step-by-step execution progress
- Error details and recovery actions
- Template matching results
- Performance statistics

## Requirements

- Python 3.7+
- OpenCV (cv2)
- PyAutoGUI
- Pillow (PIL)
- NumPy
- PyYAML
- PyInput

## Platform Support

- Windows (full support)
- Linux (full support)
- macOS (full support)

## Contributing

1. Fork the repository
2. Create a feature branch
3. Implement your changes
4. Add tests and documentation
5. Submit a pull request

## License

This project is open source. See the LICENSE file for details.

## Support

For issues and questions:
1. Check the template preparation guide
2. Review the demo script for examples
3. Examine the sample task definitions
4. Check the logs for detailed error information

## Security Note

This tool is designed for educational purposes and game automation testing. Always respect game terms of service and use responsibly.