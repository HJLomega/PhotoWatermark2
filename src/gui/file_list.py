"""
File list panel for PhotoWatermark.
"""
import tkinter as tk
from tkinter import ttk
import customtkinter as ctk
from PIL import Image, ImageTk
import os

from models.application_state import ApplicationState
from core.image_processor import ImageProcessor


class FileList:
    """File list panel showing imported images."""

    def __init__(self, parent: ctk.CTkFrame, app_state: ApplicationState, main_window):
        """
        Initialize file list panel.

        Args:
            parent: Parent frame
            app_state: Application state
            main_window: Main window reference
        """
        self.parent = parent
        self.app_state = app_state
        self.main_window = main_window

        self.thumbnail_size = (80, 80)
        self.thumbnail_cache = {}

        self.create_widgets()

    def create_widgets(self):
        """Create file list widgets."""
        # Configure parent frame
        self.parent.grid_rowconfigure(1, weight=1)
        self.parent.grid_columnconfigure(0, weight=1)

        # Title
        title_label = ctk.CTkLabel(
            self.parent,
            text="图片列表",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        title_label.grid(row=0, column=0, sticky="w", padx=5, pady=5)

        # Create scrollable frame for thumbnails
        self.scrollable_frame = ctk.CTkScrollableFrame(self.parent)
        self.scrollable_frame.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)

        # Configure grid for thumbnail layout
        self.scrollable_frame.grid_columnconfigure(0, weight=1)

        # Info label
        self.info_label = ctk.CTkLabel(
            self.parent,
            text="没有图片",
            font=ctk.CTkFont(size=10)
        )
        self.info_label.grid(row=2, column=0, sticky="w", padx=5, pady=5)

        # Bind events
        self.scrollable_frame.bind("<Configure>", self.on_frame_configure)

    def on_frame_configure(self, event):
        """Handle frame configuration change."""
        # Update thumbnail layout when frame size changes
        self.update_thumbnail_layout()

    def update_thumbnail_layout(self):
        """Update thumbnail grid layout."""
        frame_width = self.scrollable_frame.winfo_width()
        if frame_width > 0:
            # Calculate columns based on frame width
            item_width = self.thumbnail_size[0] + 20  # thumbnail + padding
            columns = max(1, frame_width // item_width)

            # Configure columns
            for i in range(columns):
                self.scrollable_frame.grid_columnconfigure(i, weight=1)

    def update_list(self):
        """Update file list display."""
        # Clear existing widgets
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()

        self.thumbnail_cache.clear()

        image_count = len(self.app_state.image_list)
        if image_count == 0:
            self.info_label.configure(text="没有图片")
            return

        # Update info label
        total_size = sum(img.file_size for img in self.app_state.image_list)
        size_mb = total_size / (1024 * 1024)
        self.info_label.configure(text=f"共 {image_count} 张图片，{size_mb:.1f} MB")

        # Create thumbnail items
        columns = 4  # Default columns
        for i, image_info in enumerate(self.app_state.image_list):
            row = i // columns
            col = i % columns

            thumbnail_item = self.create_thumbnail_item(image_info, i)
            thumbnail_item.grid(row=row, column=col, padx=5, pady=5, sticky="nsew")

    def create_thumbnail_item(self, image_info, index):
        """Create thumbnail item widget."""
        # Create frame for thumbnail
        item_frame = ctk.CTkFrame(self.scrollable_frame)
        item_frame.configure(corner_radius=8)

        # Create thumbnail image
        thumbnail_label = ctk.CTkLabel(item_frame, text="", width=80, height=80)
        thumbnail_label.pack(padx=5, pady=5)

        # Load and display thumbnail
        self.load_thumbnail(thumbnail_label, image_info)

        # Create filename label
        filename = image_info.filename
        if len(filename) > 12:
            filename = filename[:9] + "..."
        filename_label = ctk.CTkLabel(
            item_frame,
            text=filename,
            font=ctk.CTkFont(size=8),
            wraplength=70
        )
        filename_label.pack(padx=5, pady=(0, 5))

        # Bind click event
        item_frame.bind("<Button-1>", lambda e: self.on_thumbnail_click(index))
        thumbnail_label.bind("<Button-1>", lambda e: self.on_thumbnail_click(index))
        filename_label.bind("<Button-1>", lambda e: self.on_thumbnail_click(index))

        # Store reference
        item_frame.image_info = image_info
        item_frame.index = index

        return item_frame

    def load_thumbnail(self, label: ctk.CTkLabel, image_info):
        """Load and display thumbnail image."""
        try:
            # Generate thumbnail
            thumbnail = image_info.get_thumbnail(self.thumbnail_size)
            if thumbnail:
                # Convert to PhotoImage
                photo = ImageTk.PhotoImage(thumbnail)
                label.configure(image=photo)
                label.image = photo  # Keep reference
            else:
                # Show placeholder
                label.configure(text="无法加载", text_color="gray")
        except Exception as e:
            print(f"Error loading thumbnail: {e}")
            label.configure(text="错误", text_color="red")

    def on_thumbnail_click(self, index):
        """Handle thumbnail click."""
        self.app_state.set_current_image(index)
        self.main_window.update_preview()
        self.highlight_selected_thumbnail(index)

    def highlight_selected_thumbnail(self, selected_index):
        """Highlight selected thumbnail."""
        # Remove highlight from all items
        for widget in self.scrollable_frame.winfo_children():
            if hasattr(widget, 'configure'):
                widget.configure(fg_color=("gray90", "gray20"))

        # Highlight selected item
        children = self.scrollable_frame.winfo_children()
        if 0 <= selected_index < len(children):
            children[selected_index].configure(fg_color=("lightblue", "darkblue"))

    def get_selected_index(self):
        """Get selected thumbnail index."""
        return self.app_state.current_image_index

    def select_item(self, index):
        """Select item by index."""
        if 0 <= index < len(self.app_state.image_list):
            self.app_state.set_current_image(index)
            self.highlight_selected_thumbnail(index)

    def bind(self, sequence, callback):
        """Bind event to widget."""
        self.scrollable_frame.bind(sequence, callback)