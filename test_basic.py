#!/usr/bin/env python3
"""
Simple test script to verify the Task Navigation Engine installation and basic functionality.
"""

import sys
import traceback
from pathlib import Path


def test_imports():
    """Test that all modules can be imported successfully."""
    print("Testing imports...")
    
    try:
        from task_navigation import (
            NavigationEngine,
            TaskParser,
            ImageRecognition,
            StateDetector,
            ActionHooks,
            ErrorRecovery,
            TaskLogger
        )
        print("✅ All core modules imported successfully")
        return True
    except ImportError as e:
        print(f"❌ Import failed: {e}")
        return False


def test_task_parser():
    """Test task parser functionality."""
    print("\nTesting task parser...")
    
    try:
        from task_navigation import TaskParser
        
        parser = TaskParser()
        
        # Test JSON parsing
        json_content = '''
        {
            "name": "Test Task",
            "description": "A simple test task",
            "steps": [
                {
                    "name": "Test Step",
                    "type": "delay",
                    "duration": 1.0
                }
            ]
        }
        '''
        
        task_data = parser.parse_string(json_content, "json")
        print(f"✅ JSON parsing successful: {task_data['name']}")
        
        # Test YAML parsing
        yaml_content = '''
        name: "YAML Test Task"
        description: "A simple YAML test task"
        steps:
          - name: "YAML Test Step"
            type: "delay"
            duration: 1.0
        '''
        
        task_data = parser.parse_string(yaml_content, "yaml")
        print(f"✅ YAML parsing successful: {task_data['name']}")
        
        return True
    except Exception as e:
        print(f"❌ Task parser test failed: {e}")
        traceback.print_exc()
        return False


def test_image_recognition():
    """Test image recognition initialization."""
    print("\nTesting image recognition...")
    
    try:
        from task_navigation import ImageRecognition
        
        # Test initialization
        img_rec = ImageRecognition(confidence_threshold=0.8)
        print(f"✅ ImageRecognition initialized")
        print(f"   Screen resolution: {img_rec.screen_width}x{img_rec.screen_height}")
        
        return True
    except Exception as e:
        print(f"❌ Image recognition test failed: {e}")
        return False


def test_navigation_engine():
    """Test navigation engine initialization."""
    print("\nTesting navigation engine...")
    
    try:
        from task_navigation import NavigationEngine
        
        # Test initialization
        engine = NavigationEngine({
            "confidence_threshold": 0.8,
            "log_level": "INFO"
        })
        print("✅ NavigationEngine initialized")
        
        # Test task loading (if sample tasks exist)
        sample_task = Path("tasks/resource_gathering.json")
        if sample_task.exists():
            task_data = engine.load_task(str(sample_task))
            print(f"✅ Sample task loaded: {task_data['name']}")
            print(f"   Steps: {len(task_data['steps'])}")
        else:
            print("ℹ️  Sample tasks not found (run setup.py first)")
        
        return True
    except Exception as e:
        print(f"❌ Navigation engine test failed: {e}")
        return False


def test_error_recovery():
    """Test error recovery system."""
    print("\nTesting error recovery...")
    
    try:
        from task_navigation import ErrorRecovery, ErrorType
        
        recovery = ErrorRecovery()
        
        # Test error classification
        test_error = Exception("Template 'test.png' not found")
        recovery_result = recovery.handle_error(test_error, "test_step")
        
        print("✅ Error recovery system initialized")
        print(f"   Error type: {recovery_result['error_type']}")
        print(f"   Strategy: {recovery_result['strategy']}")
        
        return True
    except Exception as e:
        print(f"❌ Error recovery test failed: {e}")
        return False


def test_file_structure():
    """Test that required files and directories exist."""
    print("\nTesting file structure...")
    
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


def main():
    """Run all tests."""
    
    print("=" * 50)
    print("Task Navigation Engine - Test Suite")
    print("=" * 50)
    
    tests = [
        ("File Structure", test_file_structure),
        ("Module Imports", test_imports),
        ("Task Parser", test_task_parser),
        ("Image Recognition", test_image_recognition),
        ("Navigation Engine", test_navigation_engine),
        ("Error Recovery", test_error_recovery)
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
    
    print("\n" + "=" * 50)
    print(f"Test Results: {passed}/{total} tests passed")
    print("=" * 50)
    
    if passed == total:
        print("🎉 All tests passed! The Task Navigation Engine is ready to use.")
        print("\nNext steps:")
        print("1. Run 'python setup.py' to create template directories")
        print("2. Capture template images from your game")
        print("3. Customize task definitions for your needs")
        print("4. Run 'python demo.py' to see the system in action")
    else:
        print("⚠️  Some tests failed. Please check the errors above.")
        print("Make sure all dependencies are installed: pip install -r requirements.txt")
    
    return passed == total


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)