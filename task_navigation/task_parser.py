"""
Task Parser Module

Parses and validates task descriptors from JSON/YAML files.
"""

import json
import yaml
from typing import Dict, List, Any, Optional, Union
from pathlib import Path
import logging


class TaskParser:
    """Parses task descriptors from JSON/YAML files."""
    
    def __init__(self):
        """Initialize task parser."""
        self.logger = logging.getLogger(__name__)
        self.required_fields = ["name", "steps"]
        self.step_required_fields = ["type"]
    
    def parse_file(self, file_path: Union[str, Path]) -> Dict[str, Any]:
        """
        Parse task descriptor from file.
        
        Args:
            file_path: Path to JSON or YAML file
            
        Returns:
            Parsed task descriptor dictionary
            
        Raises:
            FileNotFoundError: If file doesn't exist
            ValueError: If file format is invalid or parsing fails
        """
        file_path = Path(file_path)
        
        if not file_path.exists():
            raise FileNotFoundError(f"Task file not found: {file_path}")
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                if file_path.suffix.lower() in ['.yaml', '.yml']:
                    task_data = yaml.safe_load(f)
                elif file_path.suffix.lower() == '.json':
                    task_data = json.load(f)
                else:
                    raise ValueError(f"Unsupported file format: {file_path.suffix}")
            
            self.logger.info(f"Successfully parsed task file: {file_path}")
            return self.validate_task(task_data)
            
        except yaml.YAMLError as e:
            raise ValueError(f"YAML parsing error: {e}")
        except json.JSONDecodeError as e:
            raise ValueError(f"JSON parsing error: {e}")
        except Exception as e:
            raise ValueError(f"Error parsing task file: {e}")
    
    def parse_string(self, content: str, format_type: str = "json") -> Dict[str, Any]:
        """
        Parse task descriptor from string.
        
        Args:
            content: Task descriptor content
            format_type: "json" or "yaml"
            
        Returns:
            Parsed task descriptor dictionary
            
        Raises:
            ValueError: If parsing fails
        """
        try:
            if format_type.lower() == "yaml":
                task_data = yaml.safe_load(content)
            elif format_type.lower() == "json":
                task_data = json.loads(content)
            else:
                raise ValueError(f"Unsupported format type: {format_type}")
            
            return self.validate_task(task_data)
            
        except yaml.YAMLError as e:
            raise ValueError(f"YAML parsing error: {e}")
        except json.JSONDecodeError as e:
            raise ValueError(f"JSON parsing error: {e}")
        except Exception as e:
            raise ValueError(f"Error parsing task content: {e}")
    
    def validate_task(self, task_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate task descriptor structure.
        
        Args:
            task_data: Task descriptor dictionary
            
        Returns:
            Validated task data
            
        Raises:
            ValueError: If validation fails
        """
        # Check required top-level fields
        for field in self.required_fields:
            if field not in task_data:
                raise ValueError(f"Missing required field: {field}")
        
        # Validate task name
        if not isinstance(task_data["name"], str) or not task_data["name"].strip():
            raise ValueError("Task name must be a non-empty string")
        
        # Validate steps
        if not isinstance(task_data["steps"], list) or not task_data["steps"]:
            raise ValueError("Task must have at least one step")
        
        # Validate each step
        for i, step in enumerate(task_data["steps"]):
            self.validate_step(step, i)
        
        # Set default values
        task_data = self.set_defaults(task_data)
        
        self.logger.info(f"Task validation successful: {task_data['name']}")
        return task_data
    
    def validate_step(self, step: Dict[str, Any], step_index: int) -> None:
        """
        Validate individual step structure.
        
        Args:
            step: Step dictionary
            step_index: Step index for error reporting
            
        Raises:
            ValueError: If validation fails
        """
        if not isinstance(step, dict):
            raise ValueError(f"Step {step_index} must be a dictionary")
        
        # Check required step fields
        for field in self.step_required_fields:
            if field not in step:
                raise ValueError(f"Step {step_index} missing required field: {field}")
        
        step_type = step["type"]
        
        # Validate step type specific requirements
        if step_type == "navigate":
            if "target" not in step:
                raise ValueError(f"Navigate step {step_index} missing 'target' field")
        
        elif step_type == "click":
            if "template" not in step:
                raise ValueError(f"Click step {step_index} missing 'template' field")
        
        elif step_type == "wait":
            if "condition" not in step:
                raise ValueError(f"Wait step {step_index} missing 'condition' field")
        
        elif step_type == "action":
            if "name" not in step:
                raise ValueError(f"Action step {step_index} missing 'name' field")
        
        elif step_type == "teleport":
            if "destination" not in step:
                raise ValueError(f"Teleport step {step_index} missing 'destination' field")
        
        else:
            self.logger.warning(f"Unknown step type: {step_type}")
    
    def set_defaults(self, task_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Set default values for optional fields.
        
        Args:
            task_data: Task descriptor dictionary
            
        Returns:
            Task data with defaults applied
        """
        # Task-level defaults
        task_data.setdefault("description", "")
        task_data.setdefault("retry_count", 3)
        task_data.setdefault("retry_delay", 1.0)
        task_data.setdefault("timeout", 30.0)
        task_data.setdefault("enabled", True)
        
        # Step-level defaults
        for step in task_data["steps"]:
            step.setdefault("timeout", 10.0)
            step.setdefault("retry_count", 3)
            step.setdefault("retry_delay", 0.5)
            step.setdefault("enabled", True)
            step.setdefault("description", "")
            
            # Step type specific defaults
            if step["type"] == "click":
                step.setdefault("button", "left")
                step.setdefault("clicks", 1)
                step.setdefault("offset", [0, 0])
                step.setdefault("wait_after", 0.5)
            
            elif step["type"] == "wait":
                step.setdefault("check_interval", 0.5)
                step.setdefault("timeout", 10.0)
            
            elif step["type"] == "navigate":
                step.setdefault("method", "auto")
                step.setdefault("confirm_arrival", True)
                step.setdefault("arrival_timeout", 15.0)
        
        return task_data
    
    def get_task_metadata(self, task_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract metadata from task descriptor.
        
        Args:
            task_data: Task descriptor dictionary
            
        Returns:
            Metadata dictionary
        """
        metadata = {
            "name": task_data["name"],
            "description": task_data.get("description", ""),
            "step_count": len(task_data["steps"]),
            "enabled": task_data.get("enabled", True),
            "retry_count": task_data.get("retry_count", 3),
            "timeout": task_data.get("timeout", 30.0)
        }
        
        # Count step types
        step_types = {}
        for step in task_data["steps"]:
            step_type = step.get("type", "unknown")
            step_types[step_type] = step_types.get(step_type, 0) + 1
        
        metadata["step_types"] = step_types
        return metadata
    
    def validate_template_paths(self, task_data: Dict[str, Any], 
                               base_path: Optional[Path] = None) -> List[str]:
        """
        Validate that all template paths exist.
        
        Args:
            task_data: Task descriptor dictionary
            base_path: Base path for relative template paths
            
        Returns:
            List of missing template paths
        """
        missing_paths = []
        
        for step in task_data["steps"]:
            if step["type"] == "click" and "template" in step:
                template_path = step["template"]
                if base_path:
                    template_path = base_path / template_path
                
                if not Path(template_path).exists():
                    missing_paths.append(str(template_path))
            
            # Check for templates in other step types
            elif "template" in step:
                template_path = step["template"]
                if base_path:
                    template_path = base_path / template_path
                
                if not Path(template_path).exists():
                    missing_paths.append(str(template_path))
        
        return missing_paths