"""
Main application entry point for PhotoWatermark.
"""
import sys
import os
import tkinter as tk
from tkinter import ttk, messagebox
import customtkinter as ctk

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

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


if __name__ == "__main__":
    main()