# Login Templates

This directory contains template images used for the login automation process.

## Required Templates

The following template images are required for the auto-login functionality:

### Login Screen Elements
- `username_field.png` - Template image of the username input field
- `password_field.png` - Template image of the password input field  
- `login_button.png` - Template image of the login/submit button

### Success Indicators
- `main_hud.png` - Template image of the main game HUD (confirms successful login)
- `character_select.png` - Template image of the character selection screen

### Error/Warning States
- `error_dialog.png` - Template image of login error dialogs
- `captcha_dialog.png` - Template image of captcha/verification dialogs

## How to Capture Templates

1. **Prepare the Game**: Launch the game and navigate to the desired screen
2. **Take Screenshots**: Use screenshot tools to capture the UI elements
3. **Crop Precisely**: Crop images to show only the specific UI element
4. **Save as PNG**: Save templates in PNG format with high quality
5. **Name Appropriately**: Use the naming convention specified above

## Template Best Practices

- **High Quality**: Use lossless PNG format
- **Unique Elements**: Include unique visual characteristics for reliable matching
- **Appropriate Size**: Keep templates reasonably sized (50x50 to 300x300 pixels)
- **Consistent Resolution**: Capture templates at the same resolution you'll use for automation
- **Avoid Transient Elements**: Don't include text that changes (like error messages)

## Testing Templates

After adding templates, test them using:

```bash
python -m mhxy_bot login --verbose
```

The system will report which templates are loaded and any issues encountered.