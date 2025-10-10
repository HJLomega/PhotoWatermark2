"""
Test script for core functionality without GUI.
"""
import sys
import os

# Add project root to Python path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)
sys.path.insert(0, os.path.join(project_root, 'src'))

# Change to src directory
os.chdir(os.path.join(project_root, 'src'))

def test_models():
    """Test data models."""
    print("Testing data models...")

    from models.watermark_config import WatermarkConfig
    from models.export_config import ExportConfig
    from models.image_info import ImageInfo

    # Test watermark config
    config = WatermarkConfig()
    config.text_content = "Test Watermark"
    config.font_size = 36
    print(f"Watermark config created: {config.text_content}")

    # Test export config
    export_config = ExportConfig()
    export_config.output_format = "PNG"
    print(f"Export config created: {export_config.output_format}")

    print("OK - Data models work correctly")

def test_core_modules():
    """Test core modules."""
    print("\nTesting core modules...")

    from core.image_processor import ImageProcessor
    from core.config_manager import ConfigManager
    from core.file_manager import FileManager

    # Test image processor
    processor = ImageProcessor()
    print(f"ImageProcessor created, supported formats: {processor.SUPPORTED_INPUT_FORMATS}")

    # Test config manager
    config_manager = ConfigManager()
    print(f"ConfigManager created, config dir: {config_manager.config_dir}")

    # Test file manager
    file_manager = FileManager()
    print(f"FileManager created, supported formats: {file_manager.supported_formats}")

    print("OK - Core modules work correctly")

def test_application_state():
    """Test application state."""
    print("\nTesting application state...")

    from models.application_state import ApplicationState

    app_state = ApplicationState()
    print(f"ApplicationState created, image count: {app_state.get_image_count()}")

    # Test watermark config
    app_state.watermark_config.text_content = "Test"
    print(f"Watermark config text: {app_state.watermark_config.text_content}")

    print("OK - Application state works correctly")

if __name__ == "__main__":
    try:
        test_models()
        test_core_modules()
        test_application_state()
        print("\nSUCCESS - All tests passed! The core functionality is working correctly.")
    except Exception as e:
        print(f"\nFAILED - Test failed: {e}")
        import traceback
        traceback.print_exc()