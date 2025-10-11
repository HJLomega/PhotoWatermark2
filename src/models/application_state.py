"""
Application state management for PhotoWatermark.
"""
from typing import List, Dict, Any, Optional
from .image_info import ImageInfo
from .watermark_config import WatermarkConfig
from .export_config import ExportConfig
import json
import os
from pathlib import Path


class ApplicationState:
    """Manages the overall application state."""

    def __init__(self):
        """Initialize application state."""
        self.image_list: List[ImageInfo] = []
        self.current_image_index: int = -1

        # Initialize watermark config with default text
        self.watermark_config: WatermarkConfig = WatermarkConfig(
            text_content="© Watermark",
            text_color=(255, 255, 255),
            text_opacity=0.8,
            position=(0.5, 0.5)  # Center position
        )

        self.export_config: ExportConfig = ExportConfig()
        self.templates: Dict[str, Dict[str, Any]] = {}
        self.is_processing: bool = False
        self.progress: float = 0.0
        self.preview_cache: Dict[str, Any] = {}
        self.config_file_path = os.path.join(Path.home(), ".photowatermark", "config.json")

    def add_image(self, image_info: ImageInfo):
        """Add image to the list."""
        self.image_list.append(image_info)
        if self.current_image_index == -1:
            self.current_image_index = 0

    def remove_image(self, index: int):
        """Remove image from the list."""
        if 0 <= index < len(self.image_list):
            del self.image_list[index]
            # Adjust current index
            if self.current_image_index >= len(self.image_list):
                self.current_image_index = len(self.image_list) - 1
            if len(self.image_list) == 0:
                self.current_image_index = -1

    def clear_images(self):
        """Clear all images."""
        self.image_list.clear()
        self.current_image_index = -1
        self.preview_cache.clear()

    def get_current_image(self) -> Optional[ImageInfo]:
        """Get current selected image."""
        if 0 <= self.current_image_index < len(self.image_list):
            return self.image_list[self.current_image_index]
        return None

    def set_current_image(self, index: int):
        """Set current selected image."""
        if 0 <= index < len(self.image_list):
            self.current_image_index = index

    def get_image_count(self) -> int:
        """Get number of images."""
        return len(self.image_list)

    def start_processing(self):
        """Start processing state."""
        self.is_processing = True
        self.progress = 0.0

    def update_progress(self, progress: float):
        """Update processing progress."""
        self.progress = max(0.0, min(100.0, progress))

    def finish_processing(self):
        """Finish processing state."""
        self.is_processing = False
        self.progress = 100.0

    def cancel_processing(self):
        """Cancel processing state."""
        self.is_processing = False
        self.progress = 0.0

    def save_template(self, name: str, watermark_config: WatermarkConfig,
                     export_config: Optional[ExportConfig] = None):
        """Save a template."""
        template_data = {
            'watermark_config': watermark_config.to_dict(),
            'export_config': export_config.to_dict() if export_config else None
        }
        self.templates[name] = template_data
        self.save_config()

    def load_template(self, name: str) -> Optional[Dict[str, Any]]:
        """Load a template."""
        return self.templates.get(name)

    def delete_template(self, name: str):
        """Delete a template."""
        if name in self.templates:
            del self.templates[name]
            self.save_config()

    def get_template_names(self) -> List[str]:
        """Get all template names."""
        return list(self.templates.keys())

    def save_config(self):
        """Save configuration to file."""
        try:
            # Create directory if it doesn't exist
            os.makedirs(os.path.dirname(self.config_file_path), exist_ok=True)

            config_data = {
                'watermark_config': self.watermark_config.to_dict(),
                'export_config': self.export_config.to_dict(),
                'templates': self.templates
            }

            with open(self.config_file_path, 'w', encoding='utf-8') as f:
                json.dump(config_data, f, indent=2, ensure_ascii=False)

        except Exception as e:
            print(f"Error saving config: {e}")

    def load_config(self):
        """Load configuration from file."""
        try:
            if os.path.exists(self.config_file_path):
                with open(self.config_file_path, 'r', encoding='utf-8') as f:
                    config_data = json.load(f)

                # Load watermark config
                if 'watermark_config' in config_data:
                    self.watermark_config = WatermarkConfig.from_dict(
                        config_data['watermark_config']
                    )

                # Load export config
                if 'export_config' in config_data:
                    self.export_config = ExportConfig.from_dict(
                        config_data['export_config']
                    )

                # Load templates
                if 'templates' in config_data:
                    self.templates = config_data['templates']

        except Exception as e:
            print(f"Error loading config: {e}")

    def add_to_preview_cache(self, key: str, preview_data: Any):
        """Add item to preview cache."""
        self.preview_cache[key] = preview_data

    def get_from_preview_cache(self, key: str) -> Optional[Any]:
        """Get item from preview cache."""
        return self.preview_cache.get(key)

    def clear_preview_cache(self):
        """Clear preview cache."""
        self.preview_cache.clear()

    def get_cache_key(self, image_path: str, watermark_config: WatermarkConfig) -> str:
        """Generate cache key for preview."""
        config_hash = hash(str(watermark_config.to_dict()))
        return f"{image_path}_{config_hash}"

    def reset_to_defaults(self):
        """Reset to default settings."""
        self.watermark_config = WatermarkConfig()
        self.export_config = ExportConfig()
        self.save_config()