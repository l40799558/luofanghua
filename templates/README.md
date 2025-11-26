# Templates Directory

This directory is used to store reference images for template matching.

## Organization

You can organize templates into subdirectories for better management:

```
templates/
├── buttons/
│   ├── ok.png
│   ├── cancel.png
│   └── submit.png
├── icons/
│   ├── search.png
│   └── settings.png
└── dialogs/
    ├── confirmation.png
    └── error.png
```

## Supported Formats

The following image formats are supported:
- PNG (recommended)
- JPG/JPEG
- BMP
- TIFF

## Best Practices

1. **Naming**: Use descriptive names for your templates
2. **Resolution**: Capture templates at the same resolution where they will be used
3. **Context**: Include minimal but sufficient context around the target element
4. **Variants**: Create separate templates for different states (enabled/disabled, hover, etc.)
5. **Size**: Keep template images as small as possible while maintaining uniqueness

## Usage Example

```python
from screen_control import TemplateLoader, wait_for_image

# Initialize loader
loader = TemplateLoader("templates")

# Load a template
ok_button = loader.load("buttons/ok.png")

# Wait for it to appear and click
result = wait_for_image(ok_button, timeout=5)
print(f"Found button at {result.center}")
```
