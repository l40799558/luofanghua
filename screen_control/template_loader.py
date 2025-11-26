"""
Template image loader with organized directory convention.
"""

import os
from pathlib import Path
from typing import Dict, Optional
import cv2
import numpy as np
from screen_control.exceptions import TemplateLoadError


class TemplateLoader:
    """
    Loader for template images with organized directory convention.
    
    Manages loading and caching of template images from a templates directory.
    Supports nested directories for organization.
    """
    
    def __init__(self, templates_dir: str = "templates"):
        """
        Initialize the template loader.
        
        Args:
            templates_dir: Path to the templates directory (relative or absolute)
        """
        self.templates_dir = Path(templates_dir)
        self._cache: Dict[str, np.ndarray] = {}
        
        # Create templates directory if it doesn't exist
        if not self.templates_dir.exists():
            self.templates_dir.mkdir(parents=True, exist_ok=True)
    
    def load(self, template_name: str, use_cache: bool = True) -> np.ndarray:
        """
        Load a template image.
        
        Args:
            template_name: Name of the template (with or without extension).
                          Can include subdirectories (e.g., "buttons/ok.png")
            use_cache: Whether to use cached template if available
            
        Returns:
            Template image as numpy array in BGR format
            
        Raises:
            TemplateLoadError: If template cannot be loaded
        """
        # Check cache first
        if use_cache and template_name in self._cache:
            return self._cache[template_name].copy()
        
        # Find the template file
        template_path = self._find_template(template_name)
        
        if not template_path:
            raise TemplateLoadError(
                template_name,
                "Template file not found. Searched in: " + str(self.templates_dir)
            )
        
        # Load the image
        try:
            image = cv2.imread(str(template_path))
            if image is None:
                raise TemplateLoadError(
                    template_name,
                    "Failed to read image file (may be corrupted or unsupported format)"
                )
            
            # Cache the image
            if use_cache:
                self._cache[template_name] = image.copy()
            
            return image
        
        except Exception as e:
            if isinstance(e, TemplateLoadError):
                raise
            raise TemplateLoadError(template_name, str(e))
    
    def _find_template(self, template_name: str) -> Optional[Path]:
        """
        Find a template file, trying common extensions if needed.
        
        Args:
            template_name: Name of the template
            
        Returns:
            Path to the template file, or None if not found
        """
        template_path = self.templates_dir / template_name
        
        # If the path exists as-is, return it
        if template_path.exists() and template_path.is_file():
            return template_path
        
        # Try common image extensions
        extensions = ['.png', '.jpg', '.jpeg', '.bmp', '.tiff']
        for ext in extensions:
            path_with_ext = Path(str(template_path) + ext)
            if path_with_ext.exists() and path_with_ext.is_file():
                return path_with_ext
        
        return None
    
    def list_templates(self, subdirectory: str = "") -> list[str]:
        """
        List all available templates in the templates directory.
        
        Args:
            subdirectory: Optional subdirectory to list (e.g., "buttons")
            
        Returns:
            List of template names (relative to templates_dir)
        """
        search_dir = self.templates_dir / subdirectory
        
        if not search_dir.exists():
            return []
        
        templates = []
        for ext in ['*.png', '*.jpg', '*.jpeg', '*.bmp', '*.tiff']:
            for path in search_dir.rglob(ext):
                # Get relative path from templates_dir
                rel_path = path.relative_to(self.templates_dir)
                templates.append(str(rel_path))
        
        return sorted(templates)
    
    def clear_cache(self) -> None:
        """Clear the template cache."""
        self._cache.clear()
    
    def preload(self, template_names: list[str]) -> None:
        """
        Preload multiple templates into cache.
        
        Args:
            template_names: List of template names to preload
        """
        for name in template_names:
            self.load(name, use_cache=True)
    
    def get_template_path(self, template_name: str) -> Optional[Path]:
        """
        Get the full path to a template file.
        
        Args:
            template_name: Name of the template
            
        Returns:
            Path to the template file, or None if not found
        """
        return self._find_template(template_name)
    
    def save_template(self, template_name: str, image: np.ndarray) -> Path:
        """
        Save an image as a template.
        
        Args:
            template_name: Name for the template (should include extension)
            image: Image to save as numpy array
            
        Returns:
            Path to the saved template
            
        Raises:
            TemplateLoadError: If template cannot be saved
        """
        template_path = self.templates_dir / template_name
        
        # Create parent directories if needed
        template_path.parent.mkdir(parents=True, exist_ok=True)
        
        try:
            success = cv2.imwrite(str(template_path), image)
            if not success:
                raise TemplateLoadError(
                    template_name,
                    "Failed to write image file"
                )
            return template_path
        
        except Exception as e:
            if isinstance(e, TemplateLoadError):
                raise
            raise TemplateLoadError(template_name, str(e))
