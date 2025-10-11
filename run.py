"""
Startup script for PhotoWatermark application.
"""
import sys
import os
import tempfile
import shutil
import traceback
import time
import logging
from datetime import datetime

# Embedded main module content - this avoids file permission issues
MAIN_MODULE_CODE = '''
"""
Main application entry point for PhotoWatermark.
"""
import sys
import os
import tkinter as tk
from tkinter import ttk, messagebox
import customtkinter as ctk

# Add src path to sys.path
if hasattr(sys, '_MEIPASS'):
    base_path = sys._MEIPASS
    sys.path.insert(0, os.path.join(base_path, 'src'))
    sys.path.insert(0, base_path)
else:
    base_path = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, base_path)

from models.application_state import ApplicationState
from core.config_manager import ConfigManager
from gui.main_window import MainWindow


class PhotoWatermarkApp:
    """Main application class."""

    def __init__(self):
        """Initialize the application."""
        # Set up customtkinter
        ctk.set_appearance_mode("System")
        ctk.set_default_color_theme("blue")

        # Initialize state and configuration
        self.app_state = ApplicationState()
        self.config_manager = ConfigManager()

        # Load configuration
        self.config_manager.load_application_state(self.app_state)
        self.config_manager.create_default_templates()

        # Create main window
        self.root = ctk.CTk()
        self.root.title("PhotoWatermark - 图片水印工具")
        self.root.geometry("1400x900")

        # Center window on screen
        self.center_window()

        # Create main window controller
        self.main_window = MainWindow(self.root, self.app_state, self.config_manager)

        # Set up close handler
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

    def center_window(self):
        """Center the window on screen."""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')

    def on_closing(self):
        """Handle application closing."""
        try:
            # Save configuration
            self.config_manager.save_application_state(self.app_state)

            # Clean up
            self.config_manager.cleanup_temp_files()

            # Close application
            self.root.destroy()

        except Exception as e:
            print(f"Error during closing: {e}")
            self.root.destroy()

    def run(self):
        """Run the application."""
        self.root.mainloop()


def main():
    """Main entry point."""
    try:
        app = PhotoWatermarkApp()
        app.run()
    except Exception as e:
        messagebox.showerror("Error", f"Application error: {e}")
        sys.exit(1)
'''

# Configure logging
def setup_logging():
    """Setup logging for debugging"""
    try:
        # Try to create log file on desktop
        desktop = os.path.expanduser("~/Desktop")
        log_file = os.path.join(desktop, "photowatermark_debug.log")

        # Create logger
        logger = logging.getLogger('PhotoWatermark')
        logger.setLevel(logging.DEBUG)

        # Remove existing handlers
        for handler in logger.handlers[:]:
            logger.removeHandler(handler)

        # Create file handler
        file_handler = logging.FileHandler(log_file, mode='a', encoding='utf-8')
        file_handler.setLevel(logging.DEBUG)

        # Create console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.DEBUG)

        # Create formatter
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)

        # Add handlers to logger
        logger.addHandler(file_handler)
        logger.addHandler(console_handler)

        return logger, log_file
    except Exception as e:
        # Fallback to console logging
        logger = logging.getLogger('PhotoWatermark')
        logger.setLevel(logging.DEBUG)
        handler = logging.StreamHandler()
        handler.setLevel(logging.DEBUG)
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        return logger, None

def log_environment_info(logger):
    """Log detailed environment information"""
    logger.info("="*50)
    logger.info("PhotoWatermark Application Startup")
    logger.info("="*50)
    logger.info(f"Python version: {sys.version}")
    logger.info(f"Platform: {sys.platform}")
    logger.info(f"Executable: {sys.executable}")
    logger.info(f"Working directory: {os.getcwd()}")
    logger.info(f"Frozen: {getattr(sys, 'frozen', False)}")

    if hasattr(sys, '_MEIPASS'):
        logger.info(f"MEIPASS: {sys._MEIPASS}")
        logger.info(f"MEIPASS exists: {os.path.exists(sys._MEIPASS)}")
        if os.path.exists(sys._MEIPASS):
            logger.info(f"MEIPASS contents: {os.listdir(sys._MEIPASS)[:10]}")  # First 10 items
            src_path = os.path.join(sys._MEIPASS, 'src')
            if os.path.exists(src_path):
                logger.info(f"MEIPASS/src exists: {os.path.exists(src_path)}")
                logger.info(f"MEIPASS/src contents: {os.listdir(src_path)}")
            else:
                logger.error("MEIPASS/src does not exist!")
    else:
        logger.info("MEIPASS: Not available")

    logger.info(f"Python path: {sys.path}")

def get_resource_path(relative_path):
    """Get absolute path to resource, works for dev and for PyInstaller"""
    try:
        # PyInstaller creates a temp folder and stores path in _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)

def load_embedded_main(logger):
    """Load main function from embedded code"""
    logger.info("Loading embedded main module...")

    try:
        # Create a temporary file to execute the embedded code
        temp_dir = tempfile.mkdtemp()
        temp_main = os.path.join(temp_dir, 'embedded_main.py')

        with open(temp_main, 'w', encoding='utf-8') as f:
            f.write(MAIN_MODULE_CODE)

        logger.info(f"Created temporary embedded main at: {temp_main}")

        # Load and execute the embedded code
        import importlib.util
        spec = importlib.util.spec_from_file_location("embedded_main", temp_main)
        embedded_module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(embedded_module)

        logger.info("Successfully loaded embedded main module")

        # Clean up temp file
        try:
            os.remove(temp_main)
            os.rmdir(temp_dir)
            logger.info("Cleaned up temporary files")
        except:
            pass

        return embedded_module.main

    except Exception as e:
        logger.error(f"Failed to load embedded main: {e}")
        logger.error(f"Traceback: {traceback.format_exc()}")
        raise

def handle_frozen_environment(logger):
    """Handle PyInstaller frozen environment using embedded main module"""
    logger.info("Starting frozen environment handling...")

    try:
        # Get the MEIPASS directory
        base_path = sys._MEIPASS
        logger.info(f"Base path: {base_path}")

        # Check if base_path exists and is accessible
        if not os.path.exists(base_path):
            raise FileNotFoundError(f"Base path does not exist: {base_path}")

        # Add to Python path
        sys.path.insert(0, base_path)
        sys.path.insert(0, os.path.join(base_path, 'src'))
        logger.info("Added paths to sys.path")

        # Load the embedded main module (this avoids file permission issues)
        logger.info("Loading embedded main module...")
        main_func = load_embedded_main(logger)

        logger.info("Successfully loaded main function from embedded module")
        return main_func

    except Exception as e:
        logger.error(f"Fatal error in handle_frozen_environment: {e}")
        logger.error(f"Traceback: {traceback.format_exc()}")

        # Show error to user
        try:
            import tkinter.messagebox as messagebox
            messagebox.showerror("启动错误",
                               f"应用程序启动失败。\n\n"
                               f"错误信息：{str(e)}\n\n"
                               f"请尝试以下解决方案：\n"
                               f"1. 右键点击EXE文件，选择'以管理员身份运行'\n"
                               f"2. 检查临时文件夹权限\n"
                               f"3. 重新安装应用程序")
        except Exception as msg_error:
            logger.error(f"Failed to show error message: {msg_error}")
            print(f"Application failed: {e}")

        sys.exit(1)

def main():
    """Main entry point"""
    # Setup logging
    logger, log_file = setup_logging()
    logger.info("Starting PhotoWatermark application...")

    # Log environment info
    log_environment_info(logger)

    try:
        # Handle PyInstaller frozen environment
        if getattr(sys, 'frozen', False):
            logger.info("Running in frozen mode")
            main_func = handle_frozen_environment(logger)
        else:
            # Running as script
            logger.info("Running in script mode")
            project_root = os.path.dirname(os.path.abspath(__file__))
            sys.path.insert(0, project_root)
            sys.path.insert(0, os.path.join(project_root, 'src'))
            os.chdir(os.path.join(project_root, 'src'))

            logger.info(f"Project root: {project_root}")
            logger.info(f"Changed working directory to: {os.path.join(project_root, 'src')}")

            # Load embedded main for script mode too
            main_func = load_embedded_main(logger)
            logger.info("Imported main successfully")

        logger.info("Starting main application...")
        main_func()
        logger.info("Main application completed successfully")

    except Exception as e:
        logger.error(f"Application failed: {e}")
        logger.error(f"Traceback: {traceback.format_exc()}")

        # Show error to user
        try:
            import tkinter.messagebox as messagebox
            error_msg = f"应用程序运行时发生错误：\n\n{str(e)}\n\n详细日志已保存到桌面上的 photowatermark_debug.log 文件。"
            messagebox.showerror("运行错误", error_msg)
        except:
            print(f"Application failed: {e}")

        sys.exit(1)

if __name__ == "__main__":
    main()