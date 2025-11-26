# Template Image Preparation Guide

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
