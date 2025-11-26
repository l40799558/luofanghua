#!/usr/bin/env python3
"""
Simple structure test that doesn't require external dependencies.
"""

import sys
import traceback
from pathlib import Path


def test_file_structure():
    """Test that required files and directories exist."""
    print("Testing file structure...")
    
    required_files = [
        "task_navigation/__init__.py",
        "task_navigation/navigation_engine.py",
        "task_navigation/image_recognition.py",
        "task_navigation/state_detector.py",
        "task_navigation/task_parser.py",
        "task_navigation/action_hooks.py",
        "task_navigation/error_recovery.py",
        "task_navigation/logger.py",
        "requirements.txt",
        "setup.py",
        "demo.py",
        "README.md"
    ]
    
    required_dirs = [
        "tasks",
        "task_navigation"
    ]
    
    missing_files = []
    missing_dirs = []
    
    for file_path in required_files:
        if not Path(file_path).exists():
            missing_files.append(file_path)
    
    for dir_path in required_dirs:
        if not Path(dir_path).is_dir():
            missing_dirs.append(dir_path)
    
    if missing_files:
        print(f"❌ Missing files: {missing_files}")
        return False
    
    if missing_dirs:
        print(f"❌ Missing directories: {missing_dirs}")
        return False
    
    print("✅ All required files and directories present")
    return True


def test_task_parser_basic():
    """Test task parser basic functionality without external dependencies."""
    print("\nTesting task parser basic structure...")
    
    try:
        # Check if the file exists and has basic structure
        parser_file = Path("task_navigation/task_parser.py")
        if not parser_file.exists():
            print("❌ Task parser file not found")
            return False
        
        # Read the file content
        with open(parser_file, 'r') as f:
            content = f.read()
        
        # Check for key classes and methods
        required_elements = [
            "class TaskParser",
            "def parse_file",
            "def parse_string",
            "def validate_task"
        ]
        
        missing_elements = []
        for element in required_elements:
            if element not in content:
                missing_elements.append(element)
        
        if missing_elements:
            print(f"❌ Missing elements in task parser: {missing_elements}")
            return False
        
        print("✅ Task parser structure looks correct")
        return True
    except Exception as e:
        print(f"❌ Task parser test failed: {e}")
        return False


def test_sample_tasks():
    """Test that sample task files exist and have valid structure."""
    print("\nTesting sample task files...")
    
    sample_tasks = [
        "tasks/resource_gathering.json",
        "tasks/quest_completion.yaml", 
        "tasks/battle_training.json",
        "tasks/teleport_navigation.yaml"
    ]
    
    missing_tasks = []
    for task_file in sample_tasks:
        if not Path(task_file).exists():
            missing_tasks.append(task_file)
    
    if missing_tasks:
        print(f"❌ Missing sample tasks: {missing_tasks}")
        return False
    
    # Test JSON task structure
    try:
        import json
        with open("tasks/resource_gathering.json", 'r') as f:
            task_data = json.load(f)
        
        required_fields = ["name", "steps"]
        for field in required_fields:
            if field not in task_data:
                print(f"❌ JSON task missing field: {field}")
                return False
        
        print("✅ JSON task structure valid")
    except Exception as e:
        print(f"❌ JSON task validation failed: {e}")
        return False
    
    # Test YAML task structure (basic check without yaml module)
    try:
        with open("tasks/quest_completion.yaml", 'r') as f:
            content = f.read()
        
        if "name:" not in content or "steps:" not in content:
            print("❌ YAML task missing required fields")
            return False
        
        print("✅ YAML task structure looks valid")
    except Exception as e:
        print(f"❌ YAML task validation failed: {e}")
        return False
    
    print("✅ All sample task files present and structured correctly")
    return True


def test_module_structure():
    """Test that all module files have the expected structure."""
    print("\nTesting module structure...")
    
    modules = {
        "navigation_engine.py": ["class NavigationEngine", "def execute_task", "def execute_step"],
        "image_recognition.py": ["class ImageRecognition", "def find_template", "def click_template"],
        "state_detector.py": ["class StateDetector", "def is_state_active", "def wait_for_location"],
        "action_hooks.py": ["class ActionHooks", "def execute_hook", "def register_hook"],
        "error_recovery.py": ["class ErrorRecovery", "def handle_error", "def register_error_handler"],
        "logger.py": ["class TaskLogger", "def start_task", "def end_task"]
    }
    
    for module_file, required_elements in modules.items():
        file_path = Path(f"task_navigation/{module_file}")
        if not file_path.exists():
            print(f"❌ Module file not found: {module_file}")
            return False
        
        try:
            with open(file_path, 'r') as f:
                content = f.read()
            
            missing_elements = []
            for element in required_elements:
                if element not in content:
                    missing_elements.append(element)
            
            if missing_elements:
                print(f"❌ {module_file} missing elements: {missing_elements}")
                return False
            
            print(f"✅ {module_file} structure correct")
        except Exception as e:
            print(f"❌ Failed to read {module_file}: {e}")
            return False
    
    return True


def test_documentation():
    """Test that documentation files exist and have content."""
    print("\nTesting documentation...")
    
    doc_files = [
        ("README.md", ["Task Navigation Engine", "Features", "Quick Start"]),
        ("tasks/README.md", ["Task Types", "Template Images", "Usage"])
    ]
    
    for doc_file, required_content in doc_files:
        file_path = Path(doc_file)
        if not file_path.exists():
            print(f"❌ Documentation file not found: {doc_file}")
            return False
        
        try:
            with open(file_path, 'r') as f:
                content = f.read()
            
            missing_content = []
            for content_item in required_content:
                if content_item not in content:
                    missing_content.append(content_item)
            
            if missing_content:
                print(f"❌ {doc_file} missing content: {missing_content}")
                return False
            
            print(f"✅ {doc_file} content looks good")
        except Exception as e:
            print(f"❌ Failed to read {doc_file}: {e}")
            return False
    
    return True


def main():
    """Run all structure tests."""
    
    print("=" * 50)
    print("Task Navigation Engine - Structure Test")
    print("=" * 50)
    
    tests = [
        ("File Structure", test_file_structure),
        ("Task Parser Basic", test_task_parser_basic),
        ("Sample Tasks", test_sample_tasks),
        ("Module Structure", test_module_structure),
        ("Documentation", test_documentation)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        try:
            if test_func():
                passed += 1
            else:
                print(f"❌ {test_name} test failed")
        except Exception as e:
            print(f"❌ {test_name} test error: {e}")
            traceback.print_exc()
    
    print("\n" + "=" * 50)
    print(f"Structure Test Results: {passed}/{total} tests passed")
    print("=" * 50)
    
    if passed == total:
        print("🎉 All structure tests passed!")
        print("\nThe Task Navigation Engine codebase is properly structured.")
        print("\nTo complete setup:")
        print("1. Install dependencies: pip install -r requirements.txt")
        print("2. Run setup script: python setup.py")
        print("3. Test full functionality: python test_basic.py")
        print("4. Run demo: python demo.py")
    else:
        print("⚠️  Some structure tests failed. Please check the errors above.")
    
    return passed == total


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)