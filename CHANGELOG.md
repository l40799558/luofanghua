# Changelog

All notable changes to the Screen Control Toolkit will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2024-11-26

### Added
- Initial release of Screen Control Toolkit
- Core screen control functionality:
  - Screenshot capture with region support
  - Mouse control (click, drag, move, scroll)
  - Keyboard input (type text, press keys, hotkeys)
- Template matching with OpenCV:
  - Single template finding with confidence thresholds
  - Multiple template finding with non-maximum suppression
  - Grayscale and color matching support
- Wait operations:
  - Wait for image to appear
  - Wait for image to disappear
  - Wait until image stabilizes (for animations)
  - Wait for custom conditions
  - Retry logic for unreliable operations
- Region system for efficient searching
- Template loader with caching and organized directory structure
- Dependency-injectable image provider for unit testing
- Comprehensive exception classes:
  - ScreenControlError (base)
  - TimeoutError
  - ImageNotFoundError
  - RegionError
  - TemplateLoadError
- Configuration system with customizable delays and timeouts
- Complete documentation:
  - README with quick start guide
  - API reference documentation
  - Basic and advanced usage examples
  - Complete workflow example
  - Contributing guide
- Comprehensive test suite:
  - Unit tests for all core components
  - Test coverage for regions, config, exceptions, template matching
  - Mock image provider for testability
- Project infrastructure:
  - setup.py for package distribution
  - requirements.txt for dependencies
  - pytest configuration
  - .gitignore for Python projects
  - templates/ directory convention

### Features
- **Testability**: MockImageProvider allows writing unit tests without requiring a real screen
- **Safety**: Configurable delays, fail-safe features, and timeout handling
- **Performance**: Template caching and region-based searching
- **Flexibility**: Adjustable confidence thresholds and fuzzy matching
- **Reliability**: Built-in retry logic and comprehensive error handling
- **Organization**: Template directory convention with subdirectory support

## [Unreleased]

### Planned
- Additional template matching algorithms
- Performance optimizations for large screens
- Multi-monitor support
- OCR integration for text recognition
- Recording and playback functionality
- Visual debugging tools
- Integration with popular testing frameworks
