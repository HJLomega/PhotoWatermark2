"""
Simple startup script for PhotoWatermark application.
"""
import sys
import os

def check_dependencies():
    """Check if required dependencies are installed."""
    required_packages = ['PIL', 'customtkinter', 'numpy']
    missing_packages = []

    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing_packages.append(package)

    if missing_packages:
        print(f"Missing required packages: {', '.join(missing_packages)}")
        print("Please install them using: pip install -r requirements.txt")
        return False

    return True

def main():
    """Main function."""
    print("Starting PhotoWatermark application...")

    # Check dependencies
    if not check_dependencies():
        return 1

    # Set up Python path
    project_root = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, project_root)
    sys.path.insert(0, os.path.join(project_root, 'src'))

    # Change to src directory
    src_dir = os.path.join(project_root, 'src')
    if os.path.exists(src_dir):
        os.chdir(src_dir)
        print(f"Changed working directory to: {src_dir}")

    try:
        # Import and run the application
        from main import main as run_app
        print("Launching application...")
        return run_app()

    except Exception as e:
        print(f"Error starting application: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main())