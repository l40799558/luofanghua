"""
Main demonstration script for the Task Navigation Engine.

This script shows how to use the navigation engine with various task types
and demonstrates the key features including image recognition, state detection,
and error recovery.
"""

import sys
import time
import logging
from pathlib import Path
from task_navigation import NavigationEngine, TaskLogger


def setup_logging():
    """Setup logging configuration."""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )


def register_custom_hooks(engine: NavigationEngine):
    """Register custom action hooks for game-specific actions."""
    
    def custom_teleport_home(**kwargs):
        """Custom hook for teleporting home."""
        try:
            import pyautogui
            # Press return key to teleport home
            pyautogui.press('r')
            time.sleep(3.0)
            return True
        except Exception:
            return False
    
    def use_return_scroll(**kwargs):
        """Custom hook for using return scroll."""
        try:
            import pyautogui
            # Open inventory and use return scroll
            pyautogui.press('i')
            time.sleep(1.0)
            # This would need to be customized based on your game
            pyautogui.press('escape')
            time.sleep(0.5)
            return True
        except Exception:
            return False
    
    def open_teleport_menu(**kwargs):
        """Custom hook for opening teleport menu."""
        try:
            import pyautogui
            teleport_key = kwargs.get('teleport_key', 't')
            pyautogui.press(teleport_key)
            time.sleep(1.5)
            return True
        except Exception:
            return False
    
    # Register custom hooks
    engine.register_action_hook("custom_teleport_home", custom_teleport_home)
    engine.register_action_hook("use_return_scroll", use_return_scroll)
    engine.register_action_hook("open_teleport_menu", open_teleport_menu)


def register_state_and_location_templates(engine: NavigationEngine):
    """Register common state and location templates."""
    
    # Register common states
    engine.register_state_templates("in_combat", [
        "templates/states/combat_ui.png",
        "templates/states/health_bar.png"
    ])
    
    engine.register_state_templates("not_in_combat", [
        "templates/states/peaceful_ui.png"
    ])
    
    engine.register_state_templates("in_dialog", [
        "templates/states/dialog_box.png",
        "templates/states/conversation.png"
    ])
    
    engine.register_state_templates("quest_complete", [
        "templates/states/quest_complete.png",
        "templates/states/reward_received.png"
    ])
    
    engine.register_state_templates("not_gathering", [
        "templates/states/normal_ui.png"
    ])
    
    # Register common locations
    engine.register_location_templates("capital_city", [
        "templates/locations/capital_city_marker.png",
        "templates/locations/capital_city_sign.png"
    ])
    
    engine.register_location_templates("iron_mine", [
        "templates/locations/mine_entrance.png",
        "templates/locations/mining_area.png"
    ])
    
    engine.register_location_templates("training_grounds", [
        "templates/locations/training_sign.png",
        "templates/locations/dummy_area.png"
    ])


def demonstrate_task_execution():
    """Demonstrate task execution with various task types."""
    
    print("=" * 60)
    print("Task Navigation Engine Demonstration")
    print("=" * 60)
    
    # Initialize navigation engine
    config = {
        "confidence_threshold": 0.8,
        "log_level": logging.INFO,
        "log_file": "logs/navigation_engine.log",
        "enable_console": True,
        "template_base_path": Path("templates")
    }
    
    engine = NavigationEngine(config)
    
    # Register custom hooks and templates
    register_custom_hooks(engine)
    register_state_and_location_templates(engine)
    
    # List of sample tasks to execute
    sample_tasks = [
        "tasks/resource_gathering.json",
        "tasks/quest_completion.yaml", 
        "tasks/battle_training.json",
        "tasks/teleport_navigation.yaml"
    ]
    
    print(f"\nFound {len(sample_tasks)} sample tasks:")
    for i, task_file in enumerate(sample_tasks, 1):
        print(f"  {i}. {task_file}")
    
    print("\n" + "=" * 60)
    print("Starting Task Execution Demo")
    print("=" * 60)
    
    # Execute each sample task
    for task_file in sample_tasks:
        print(f"\n{'-' * 40}")
        print(f"Loading task: {task_file}")
        print(f"{'-' * 40}")
        
        try:
            # Load task
            task_data = engine.load_task(task_file)
            
            # Display task metadata
            metadata = engine.task_parser.get_task_metadata(task_data)
            print(f"Task: {metadata['name']}")
            print(f"Description: {metadata['description']}")
            print(f"Steps: {metadata['step_count']}")
            print(f"Step types: {metadata['step_types']}")
            
            # Ask user if they want to execute this task
            # In a real scenario, you might want to remove this interactive prompt
            # For demo purposes, we'll just show what would happen
            print(f"\nWould execute task with {len(task_data['steps'])} steps")
            print("Task execution would proceed with:")
            for i, step in enumerate(task_data['steps'], 1):
                step_name = step.get('name', f'step_{i}')
                step_type = step['type']
                print(f"  {i}. {step_name} ({step_type})")
            
            # Uncomment the following lines to actually execute tasks:
            # print(f"\nExecuting task: {task_data['name']}")
            # success = engine.execute_task(task_data)
            # print(f"Task execution result: {'SUCCESS' if success else 'FAILED'}")
            
            print(f"\nTask '{task_data['name']}' loaded successfully!")
            print("(Actual execution commented out for demo)")
            
        except Exception as e:
            print(f"Failed to load or execute task {task_file}: {e}")
        
        # Small delay between tasks
        time.sleep(1)
    
    # Display execution statistics
    print("\n" + "=" * 60)
    print("Execution Statistics")
    print("=" * 60)
    
    stats = engine.get_execution_stats()
    print(f"Tasks completed: {stats['tasks_completed']}")
    print(f"Tasks failed: {stats['tasks_failed']}")
    print(f"Steps completed: {stats['steps_completed']}")
    print(f"Steps failed: {stats['steps_failed']}")
    print(f"Total execution time: {stats['total_execution_time']:.2f}s")


def demonstrate_error_recovery():
    """Demonstrate error recovery mechanisms."""
    
    print("\n" + "=" * 60)
    print("Error Recovery Demonstration")
    print("=" * 60)
    
    from task_navigation.error_recovery import ErrorRecovery, ErrorType, RecoveryStrategy
    
    # Create error recovery instance
    error_recovery = ErrorRecovery()
    
    # Set up recovery strategies for different steps
    error_recovery.set_recovery_strategy("click_target", RecoveryStrategy.RETRY)
    error_recovery.set_recovery_strategy("navigate_to_location", RecoveryStrategy.ALTERNATIVE)
    error_recovery.set_recovery_strategy("gather_resource", RecoveryStrategy.SKIP)
    
    # Set retry configurations
    error_recovery.set_retry_config("click_target", 3, [0.5, 1.0, 2.0])
    error_recovery.set_retry_config("navigate_to_location", 2, [1.0, 2.0])
    
    # Simulate error handling
    print("Simulating error scenarios:")
    
    # Scenario 1: Template not found (retry)
    print("\n1. Template not found error:")
    error = Exception("Template 'target.png' not found")
    result = error_recovery.handle_error(error, "click_target", {"current_retry": 0})
    print(f"   Strategy: {result['strategy']}")
    print(f"   Should retry: {result['should_retry']}")
    print(f"   Retry delay: {result['retry_delay']}")
    
    # Scenario 2: Navigation timeout (alternative strategy)
    print("\n2. Navigation timeout error:")
    error = Exception("Navigation timeout after 30 seconds")
    result = error_recovery.handle_error(error, "navigate_to_location", {"current_retry": 1})
    print(f"   Strategy: {result['strategy']}")
    print(f"   Alternative actions: {result['alternative_actions']}")
    
    # Scenario 3: Resource gathering failure (skip)
    print("\n3. Resource gathering failure:")
    error = Exception("Resource node depleted")
    result = error_recovery.handle_error(error, "gather_resource", {"current_retry": 0})
    print(f"   Strategy: {result['strategy']}")
    print(f"   Should skip: {result['should_skip']}")


def demonstrate_image_recognition():
    """Demonstrate image recognition capabilities."""
    
    print("\n" + "=" * 60)
    print("Image Recognition Demonstration")
    print("=" * 60)
    
    from task_navigation.image_recognition import ImageRecognition
    
    # Initialize image recognition
    image_recognition = ImageRecognition(confidence_threshold=0.8)
    
    print("Image Recognition Features:")
    print("1. Template matching with multiple methods")
    print("2. Multiple template detection with overlap filtering")
    print("3. Screen capture with region support")
    print("4. Automatic clicking on template matches")
    print("5. Wait for template appearance")
    print("6. Screenshot saving")
    
    # Show current screen resolution
    width, height = image_recognition.screen_width, image_recognition.screen_height
    print(f"\nCurrent screen resolution: {width}x{height}")
    
    print("\nNote: Actual image recognition requires template images")
    print("Template images should be placed in the 'templates/' directory:")
    print("  - minimap/ - Minimap icons and locations")
    print("  - ui/ - User interface elements")
    print("  - npcs/ - NPC portraits and indicators")
    print("  - items/ - Item and resource icons")
    print("  - locations/ - Location markers and signs")


def main():
    """Main demonstration function."""
    
    setup_logging()
    
    print("Task Navigation Engine - Demonstration")
    print("This demo showcases the modular task automation system")
    print("with image recognition, state detection, and error recovery.\n")
    
    try:
        # Run demonstrations
        demonstrate_task_execution()
        demonstrate_error_recovery()
        demonstrate_image_recognition()
        
        print("\n" + "=" * 60)
        print("Demonstration Complete!")
        print("=" * 60)
        print("\nTo use the navigation engine:")
        print("1. Prepare template images in the templates/ directory")
        print("2. Customize task definitions for your specific game")
        print("3. Register game-specific hooks and state templates")
        print("4. Run tasks using NavigationEngine.load_task() and execute_task()")
        
    except KeyboardInterrupt:
        print("\nDemonstration interrupted by user")
    except Exception as e:
        print(f"\nDemonstration failed with error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()