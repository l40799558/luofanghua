"""
Example script demonstrating MHXY Bot auto-login functionality.

This script shows how to use the MHXY Bot's auto-login feature
both programmatically and via CLI.
"""

import sys
from pathlib import Path

# Add src directory to path for imports
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from mhxy_bot import login, LoginResult
from mhxy_bot.config import Settings


def main():
    """Demonstrate auto-login functionality."""
    print("🎮 MHXY Bot - Auto Login Example")
    print("=" * 50)
    
    # Load test config and check configuration
    from dotenv import load_dotenv
    load_dotenv(".env.test")
    settings = Settings()
    
    print("📋 Checking configuration...")
    errors = settings.validate()
    if errors:
        print("❌ Configuration errors found:")
        for error in errors:
            print(f"   - {error}")
        print("\nPlease fix these errors in your .env file before proceeding.")
        return
    
    print("✅ Configuration is valid")
    print(f"   Game Type: {settings.GAME_TYPE}")
    print(f"   Window Title: {settings.GAME_WINDOW_TITLE}")
    print(f"   Max Retries: {settings.MAX_RETRIES}")
    print(f"   Confidence Threshold: {settings.CONFIDENCE_THRESHOLD}")
    
    # Perform login
    print("\n🔐 Starting auto-login process...")
    print("   Make sure:")
    print("   - Game is not already running")
    print("   - Templates are captured in templates/login/")
    print("   - You have proper system permissions")
    print()
    
    input("Press Enter to continue, or Ctrl+C to cancel...")
    
    result: LoginResult = login()
    
    # Report results
    print("\n" + "=" * 50)
    if result.success:
        print("🎉 LOGIN SUCCESSFUL!")
        print(f"   Attempts: {result.attempt_count}")
        print(f"   Message: {result.message}")
        print(f"   Duration: {result.timestamp:.2f}s")
    else:
        print("❌ LOGIN FAILED!")
        print(f"   Attempts: {result.attempt_count}")
        print(f"   Error: {result.message}")
        print(f"   Duration: {result.timestamp:.2f}s")
        
        print("\nTroubleshooting tips:")
        print("   - Check if templates are correctly captured")
        print("   - Verify game window title matches configuration")
        print("   - Ensure credentials are correct")
        print("   - Check logs/mhxy_bot.log for detailed errors")
    
    print("\n" + "=" * 50)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Login process interrupted by user")
    except Exception as e:
        print(f"\n\n💥 Unexpected error: {e}")
        import traceback
        traceback.print_exc()