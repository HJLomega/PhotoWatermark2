"""
Preview panel for PhotoWatermark.
"""
import tkinter as tk
from tkinter import ttk
import customtkinter as ctk
from PIL import Image, ImageTk
import os

from models.application_state import ApplicationState
from core.image_processor import ImageProcessor
from core.watermark_engine import WatermarkEngine


class PreviewPanel:
    """Preview panel showing image with watermark."""

    def __init__(self, parent: ctk.CTkFrame, app_state: ApplicationState, main_window):
        """
        Initialize preview panel.

        Args:
            parent: Parent frame
            app_state: Application state
            main_window: Main window reference
        """
        self.parent = parent
        self.app_state = app_state
        self.main_window = main_window

        self.image_processor = ImageProcessor()
        self.watermark_engine = WatermarkEngine()

        self.preview_size = (600, 400)
        self.current_photo_image = None

        self.create_widgets()

    def create_widgets(self):
        """Create preview panel widgets."""
        # Configure parent frame
        self.parent.grid_rowconfigure(0, weight=1)
        self.parent.grid_columnconfigure(0, weight=1)

        # Title
        title_label = ctk.CTkLabel(
            self.parent,
            text="预览",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        title_label.grid(row=0, column=0, sticky="w", padx=5, pady=5)

        # Preview frame
        self.preview_frame = ctk.CTkFrame(self.parent)
        self.preview_frame.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)
        self.preview_frame.grid_rowconfigure(0, weight=1)
        self.preview_frame.grid_columnconfigure(0, weight=1)

        # Canvas for preview
        self.canvas = tk.Canvas(
            self.preview_frame,
            bg="black",
            highlightthickness=0
        )
        self.canvas.grid(row=0, column=0, sticky="nsew")

        # Position buttons frame
        self.position_frame = ctk.CTkFrame(self.parent)
        self.position_frame.grid(row=2, column=0, sticky="ew", padx=5, pady=5)

        # Create position grid buttons
        self.create_position_buttons()

        # Info label
        self.info_label = ctk.CTkLabel(
            self.parent,
            text="请选择图片进行预览",
            font=ctk.CTkFont(size=10)
        )
        self.info_label.grid(row=3, column=0, sticky="w", padx=5, pady=5)

        # Bind events
        self.canvas.bind("<Configure>", self.on_canvas_configure)
        self.canvas.bind("<Button-1>", self.on_canvas_click)
        self.canvas.bind("<B1-Motion>", self.on_canvas_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_canvas_release)

        # Drag state
        self.drag_start_x = 0
        self.drag_start_y = 0
        self.is_dragging = False

    def create_position_buttons(self):
        """Create position grid buttons."""
        positions = [
            ("左上", "top_left"), ("中上", "top_center"), ("右上", "top_right"),
            ("左中", "middle_left"), ("居中", "center"), ("右中", "middle_right"),
            ("左下", "bottom_left"), ("中下", "bottom_center"), ("右下", "bottom_right")
        ]

        for i, (text, position_key) in enumerate(positions):
            row = i // 3
            col = i % 3

            btn = ctk.CTkButton(
                self.position_frame,
                text=text,
                width=60,
                height=30,
                command=lambda pk=position_key: self.set_preset_position(pk)
            )
            btn.grid(row=row, column=col, padx=2, pady=2)

            # Configure grid
            self.position_frame.grid_rowconfigure(row, weight=1)
            self.position_frame.grid_columnconfigure(col, weight=1)

    def on_canvas_configure(self, event):
        """Handle canvas configuration change."""
        self.update_preview()

    def on_canvas_click(self, event):
        """Handle canvas click for manual positioning."""
        if self.app_state.get_current_image():
            self.drag_start_x = event.x
            self.drag_start_y = event.y
            self.is_dragging = True

    def on_canvas_drag(self, event):
        """Handle canvas drag for manual positioning."""
        if self.is_dragging and self.app_state.get_current_image():
            # Calculate relative position
            canvas_width = self.canvas.winfo_width()
            canvas_height = self.canvas.winfo_height()

            if canvas_width > 0 and canvas_height > 0:
                rel_x = event.x / canvas_width
                rel_y = event.y / canvas_height

                # Clamp to valid range
                rel_x = max(0.1, min(0.9, rel_x))
                rel_y = max(0.1, min(0.9, rel_y))

                # Update watermark position
                self.app_state.watermark_config.position = (rel_x, rel_y)
                self.update_preview()

    def on_canvas_release(self, event):
        """Handle canvas drag release."""
        self.is_dragging = False

    def set_preset_position(self, position_key):
        """Set watermark to preset position."""
        self.app_state.watermark_config.set_preset_position(position_key)
        self.update_preview()

    def update_preview(self):
        """Update preview display."""
        current_image = self.app_state.get_current_image()
        if not current_image:
            self.canvas.delete("all")
            self.info_label.configure(text="请选择图片进行预览")
            return

        try:
            # Generate cache key
            cache_key = self.app_state.get_cache_key(
                current_image.file_path,
                self.app_state.watermark_config
            )

            # Check cache first
            cached_preview = self.app_state.get_from_preview_cache(cache_key)
            if cached_preview:
                self.display_preview_image(cached_preview)
                return

            # Load image
            image = self.image_processor.load_image(current_image.file_path)
            if not image:
                self.canvas.delete("all")
                self.info_label.configure(text="无法加载图片")
                return

            # Create preview with watermark
            preview = self.watermark_engine.create_watermark_preview(
                image,
                self.app_state.watermark_config,
                self.preview_size
            )

            # Cache the preview
            self.app_state.add_to_preview_cache(cache_key, preview)

            # Display preview
            self.display_preview_image(preview)

            # Update info
            self.update_info_label(current_image)

        except Exception as e:
            print(f"Error updating preview: {e}")
            self.canvas.delete("all")
            self.info_label.configure(text=f"预览错误: {e}")

    def display_preview_image(self, image):
        """Display image on canvas."""
        # Clear canvas
        self.canvas.delete("all")

        # Get canvas size
        canvas_width = self.canvas.winfo_width()
        canvas_height = self.canvas.winfo_height()

        if canvas_width <= 1 or canvas_height <= 1:
            return

        # Calculate scaling to fit canvas
        img_width, img_height = image.size
        scale_w = canvas_width / img_width
        scale_h = canvas_height / img_height
        scale = min(scale_w, scale_h, 1.0)  # Don't scale up

        # Calculate display size and position
        display_width = int(img_width * scale)
        display_height = int(img_height * scale)

        x = (canvas_width - display_width) // 2
        y = (canvas_height - display_height) // 2

        # Resize image for display
        if scale != 1.0:
            image = image.resize((display_width, display_height), Image.Resampling.LANCZOS)

        # Convert to PhotoImage
        self.current_photo_image = ImageTk.PhotoImage(image)

        # Display on canvas
        self.canvas.create_image(
            x + display_width // 2,
            y + display_height // 2,
            image=self.current_photo_image,
            anchor="center"
        )

    def update_info_label(self, image_info):
        """Update info label with image information."""
        try:
            info_text = (
                f"文件: {image_info.filename}\n"
                f"尺寸: {image_info.get_dimensions_str()}\n"
                f"大小: {image_info.get_file_size_mb():.1f} MB\n"
                f"格式: {image_info.format}"
            )
            self.info_label.configure(text=info_text)
        except Exception as e:
            self.info_label.configure(text="信息加载失败")

    def clear_preview(self):
        """Clear preview display."""
        self.canvas.delete("all")
        self.info_label.configure(text="请选择图片进行预览")
        if self.current_photo_image:
            self.current_photo_image = None

    def refresh_preview(self):
        """Force refresh of preview."""
        self.app_state.clear_preview_cache()
        self.update_preview()