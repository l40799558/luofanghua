"""
Unit tests for image providers.
"""

import pytest
import numpy as np
from screen_control.image_provider import MockImageProvider
from screen_control.region import Region


def test_mock_provider_creation():
    """Test creating a mock image provider."""
    provider = MockImageProvider()
    assert provider is not None


def test_mock_provider_screen_size():
    """Test getting screen size from mock provider."""
    provider = MockImageProvider(screen_size=(1920, 1080))
    assert provider.get_screen_size() == (1920, 1080)


def test_mock_provider_blank_capture():
    """Test capturing blank image when no image is set."""
    provider = MockImageProvider(screen_size=(800, 600))
    
    # Full screen capture
    image = provider.capture()
    assert image.shape == (600, 800, 3)
    assert image.dtype == np.uint8
    assert np.all(image == 0)


def test_mock_provider_set_image():
    """Test setting and capturing a custom image."""
    # Create a test image
    test_image = np.ones((600, 800, 3), dtype=np.uint8) * 128
    
    provider = MockImageProvider()
    provider.set_image(test_image)
    
    captured = provider.capture()
    assert np.array_equal(captured, test_image)


def test_mock_provider_region_capture():
    """Test capturing a specific region."""
    # Create a test image with different values in different areas
    test_image = np.zeros((600, 800, 3), dtype=np.uint8)
    test_image[100:200, 100:200] = 255  # White square
    
    provider = MockImageProvider(test_image)
    
    # Capture the white square region
    region = Region(x=100, y=100, width=100, height=100)
    region_image = provider.capture(region)
    
    assert region_image.shape == (100, 100, 3)
    assert np.all(region_image == 255)


def test_mock_provider_blank_region():
    """Test capturing region from blank image."""
    provider = MockImageProvider()
    
    region = Region(x=100, y=100, width=200, height=150)
    region_image = provider.capture(region)
    
    assert region_image.shape == (150, 200, 3)
    assert np.all(region_image == 0)


def test_mock_provider_copy():
    """Test that captured images are copies, not references."""
    test_image = np.ones((600, 800, 3), dtype=np.uint8) * 128
    provider = MockImageProvider(test_image)
    
    captured1 = provider.capture()
    captured2 = provider.capture()
    
    # Modify captured1
    captured1[0, 0] = [255, 255, 255]
    
    # captured2 should not be affected
    assert not np.array_equal(captured1[0, 0], captured2[0, 0])
