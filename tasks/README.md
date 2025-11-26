# Sample Task Definitions

This directory contains sample task definitions in JSON and YAML format for the task navigation engine.

## Task Types

### 1. Resource Gathering Task
- `resource_gathering.json` - Automated resource collection
- Demonstrates navigation, clicking, and action hooks

### 2. Quest Completion Task  
- `quest_completion.yaml` - Quest automation workflow
- Shows dialog interactions and state detection

### 3. Battle Training Task
- `battle_training.json` - Combat automation
- Includes battle start hooks and state detection

### 4. Teleport Navigation Task
- `teleport_navigation.yaml` - Fast travel automation
- Demonstrates teleport mechanics and location confirmation

## Template Images

Template images should be placed in the `templates/` directory:
- `minimap/` - Minimap icons and locations
- `ui/` - User interface elements
- `npcs/` - NPC portraits and indicators
- `items/` - Item and resource icons
- `locations/` - Location markers and signs

## Usage

```python
from task_navigation import NavigationEngine

# Initialize engine
engine = NavigationEngine()

# Load and execute a task
task_data = engine.load_task("tasks/resource_gathering.json")
success = engine.execute_task(task_data)
```