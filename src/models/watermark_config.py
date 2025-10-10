"""
Watermark configuration model for PhotoWatermark application.
"""
from typing import Tuple, Dict, Any
import json
from dataclasses import dataclass, asdict


@dataclass
class WatermarkConfig:
    """Configuration for watermark settings."""

    # Watermark type
    type: str = 'text'  # 'text' or 'image'

    # Text watermark settings
    text_content: str = ""
    font_family: str = "Arial"
    font_size: int = 24
    font_bold: bool = False
    font_italic: bool = False
    text_color: Tuple[int, int, int] = (255, 255, 255)  # RGB
    text_opacity: float = 0.8

    # Image watermark settings
    watermark_image_path: str = ""
    watermark_scale: float = 1.0
    image_opacity: float = 0.8

    # Common settings
    position: Tuple[float, float] = (0.5, 0.5)  # Relative position (0-1)
    rotation: float = 0  # Rotation angle in degrees

    # Effects
    shadow_enabled: bool = False
    shadow_color: Tuple[int, int, int] = (0, 0, 0)
    shadow_offset: Tuple[int, int] = (2, 2)
    shadow_blur: int = 2

    stroke_enabled: bool = False
    stroke_color: Tuple[int, int, int] = (0, 0, 0)
    stroke_width: int = 1

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'WatermarkConfig':
        """Create from dictionary."""
        return cls(**data)

    def to_json(self) -> str:
        """Convert to JSON string."""
        return json.dumps(self.to_dict(), indent=2)

    @classmethod
    def from_json(cls, json_str: str) -> 'WatermarkConfig':
        """Create from JSON string."""
        data = json.loads(json_str)
        return cls.from_dict(data)

    def copy(self) -> 'WatermarkConfig':
        """Create a copy of this configuration."""
        return WatermarkConfig.from_dict(self.to_dict())

    def validate(self) -> bool:
        """Validate configuration settings."""
        # Validate type
        if self.type not in ['text', 'image']:
            return False

        # Validate text settings
        if self.type == 'text':
            if not self.text_content.strip():
                return False
            if self.font_size <= 0:
                return False
            if not (0 <= self.text_opacity <= 1):
                return False

        # Validate image settings
        if self.type == 'image':
            if not self.watermark_image_path:
                return False
            if self.watermark_scale <= 0:
                return False
            if not (0 <= self.image_opacity <= 1):
                return False

        # Validate common settings
        if not (0 <= self.position[0] <= 1) or not (0 <= self.position[1] <= 1):
            return False

        if not (-180 <= self.rotation <= 180):
            return False

        # Validate colors
        for color in [self.text_color, self.shadow_color, self.stroke_color]:
            if not all(0 <= c <= 255 for c in color):
                return False

        return True

    def get_position_pixels(self, image_size: Tuple[int, int],
                          watermark_size: Tuple[int, int]) -> Tuple[int, int]:
        """
        Convert relative position to pixel coordinates.

        Args:
            image_size: Size of the base image (width, height)
            watermark_size: Size of the watermark (width, height)

        Returns:
            Pixel coordinates (x, y) for watermark top-left corner
        """
        img_width, img_height = image_size
        wm_width, wm_height = watermark_size

        # Calculate center position
        center_x = int(img_width * self.position[0])
        center_y = int(img_height * self.position[1])

        # Convert to top-left coordinates
        x = center_x - wm_width // 2
        y = center_y - wm_height // 2

        return x, y

    def get_preset_positions(self) -> Dict[str, Tuple[float, float]]:
        """
        Get preset position coordinates.

        Returns:
            Dictionary of position names to relative coordinates
        """
        return {
            'top_left': (0.1, 0.1),
            'top_center': (0.5, 0.1),
            'top_right': (0.9, 0.1),
            'middle_left': (0.1, 0.5),
            'center': (0.5, 0.5),
            'middle_right': (0.9, 0.5),
            'bottom_left': (0.1, 0.9),
            'bottom_center': (0.5, 0.9),
            'bottom_right': (0.9, 0.9)
        }

    def set_preset_position(self, position_name: str):
        """
        Set position to a preset location.

        Args:
            position_name: Name of the preset position
        """
        presets = self.get_preset_positions()
        if position_name in presets:
            self.position = presets[position_name]