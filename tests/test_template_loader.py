"""
Unit tests for TemplateLoader.
"""

import pytest
import numpy as np
import cv2
import tempfile
import shutil
from pathlib import Path
from screen_control.template_loader import TemplateLoader
from screen_control.exceptions import TemplateLoadError


@pytest.fixture
def temp_templates_dir():
    """Create a temporary templates directory."""
    temp_dir = tempfile.mkdtemp()
    yield temp_dir
    shutil.rmtree(temp_dir)


@pytest.fixture
def template_loader(temp_templates_dir):
    """Create a template loader with temporary directory."""
    return TemplateLoader(temp_templates_dir)


def create_test_image(width=100, height=100, color=(255, 0, 0)):
    """Helper to create a test image."""
    image = np.zeros((height, width, 3), dtype=np.uint8)
    image[:, :] = color
    return image


def test_loader_creation(temp_templates_dir):
    """Test creating a template loader."""
    loader = TemplateLoader(temp_templates_dir)
    assert loader.templates_dir == Path(temp_templates_dir)


def test_loader_creates_directory():
    """Test that loader creates templates directory if it doesn't exist."""
    with tempfile.TemporaryDirectory() as temp_dir:
        templates_path = Path(temp_dir) / "templates"
        loader = TemplateLoader(str(templates_path))
        assert templates_path.exists()


def test_save_and_load_template(template_loader, temp_templates_dir):
    """Test saving and loading a template."""
    # Create and save a template
    test_image = create_test_image(color=(0, 255, 0))
    template_name = "test_template.png"
    
    saved_path = template_loader.save_template(template_name, test_image)
    assert saved_path.exists()
    
    # Load the template
    loaded_image = template_loader.load(template_name)
    assert loaded_image.shape == test_image.shape
    assert np.array_equal(loaded_image, test_image)


def test_load_template_with_extension(template_loader, temp_templates_dir):
    """Test loading template with explicit extension."""
    test_image = create_test_image()
    template_loader.save_template("button.png", test_image)
    
    # Load with extension
    loaded = template_loader.load("button.png")
    assert loaded is not None


def test_load_template_without_extension(template_loader, temp_templates_dir):
    """Test loading template without extension (auto-detect)."""
    test_image = create_test_image()
    template_loader.save_template("button.png", test_image)
    
    # Load without extension
    loaded = template_loader.load("button")
    assert loaded is not None


def test_load_nonexistent_template(template_loader):
    """Test loading a template that doesn't exist."""
    with pytest.raises(TemplateLoadError) as exc_info:
        template_loader.load("nonexistent.png")
    
    assert "not found" in str(exc_info.value).lower()


def test_save_template_with_subdirectory(template_loader):
    """Test saving template in subdirectory."""
    test_image = create_test_image()
    
    saved_path = template_loader.save_template("buttons/ok.png", test_image)
    assert saved_path.exists()
    assert "buttons" in str(saved_path)


def test_load_template_from_subdirectory(template_loader):
    """Test loading template from subdirectory."""
    test_image = create_test_image()
    template_loader.save_template("buttons/ok.png", test_image)
    
    loaded = template_loader.load("buttons/ok.png")
    assert loaded is not None


def test_list_templates_empty(template_loader):
    """Test listing templates in empty directory."""
    templates = template_loader.list_templates()
    assert templates == []


def test_list_templates(template_loader):
    """Test listing templates."""
    # Create some templates
    test_image = create_test_image()
    template_loader.save_template("template1.png", test_image)
    template_loader.save_template("template2.png", test_image)
    template_loader.save_template("buttons/ok.png", test_image)
    
    templates = template_loader.list_templates()
    assert len(templates) >= 3
    assert any("template1" in t for t in templates)
    assert any("template2" in t for t in templates)
    assert any("buttons" in t and "ok" in t for t in templates)


def test_list_templates_subdirectory(template_loader):
    """Test listing templates in specific subdirectory."""
    test_image = create_test_image()
    template_loader.save_template("buttons/ok.png", test_image)
    template_loader.save_template("buttons/cancel.png", test_image)
    template_loader.save_template("icons/search.png", test_image)
    
    button_templates = template_loader.list_templates("buttons")
    assert len(button_templates) >= 2
    assert any("ok" in t for t in button_templates)
    assert any("cancel" in t for t in button_templates)


def test_cache_usage(template_loader):
    """Test that caching works."""
    test_image = create_test_image()
    template_loader.save_template("cached.png", test_image)
    
    # Load twice
    loaded1 = template_loader.load("cached.png", use_cache=True)
    loaded2 = template_loader.load("cached.png", use_cache=True)
    
    # Both should be valid
    assert loaded1 is not None
    assert loaded2 is not None


def test_cache_clear(template_loader):
    """Test clearing the cache."""
    test_image = create_test_image()
    template_loader.save_template("cached.png", test_image)
    
    # Load to populate cache
    template_loader.load("cached.png", use_cache=True)
    
    # Clear cache
    template_loader.clear_cache()
    
    # Should still be able to load
    loaded = template_loader.load("cached.png", use_cache=True)
    assert loaded is not None


def test_preload_templates(template_loader):
    """Test preloading multiple templates."""
    test_image = create_test_image()
    template_loader.save_template("template1.png", test_image)
    template_loader.save_template("template2.png", test_image)
    template_loader.save_template("template3.png", test_image)
    
    # Preload
    template_loader.preload(["template1.png", "template2.png", "template3.png"])
    
    # Should be able to load from cache
    loaded = template_loader.load("template1.png", use_cache=True)
    assert loaded is not None


def test_get_template_path(template_loader):
    """Test getting template path."""
    test_image = create_test_image()
    template_loader.save_template("test.png", test_image)
    
    path = template_loader.get_template_path("test.png")
    assert path is not None
    assert path.exists()


def test_get_template_path_nonexistent(template_loader):
    """Test getting path of nonexistent template."""
    path = template_loader.get_template_path("nonexistent.png")
    assert path is None
