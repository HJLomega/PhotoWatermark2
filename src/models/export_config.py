"""
Export configuration model for PhotoWatermark application.
"""
from typing import Dict, Any
import json
from dataclasses import dataclass, asdict
from pathlib import Path
import os


@dataclass
class ExportConfig:
    """Configuration for export settings."""

    output_folder: str = ""
    naming_rule: str = "prefix"  # 'original', 'prefix', 'suffix'
    prefix: str = "wm_"
    suffix: str = "_watermarked"
    output_format: str = "JPEG"  # 'JPEG' or 'PNG'
    jpeg_quality: int = 85
    resize_option: str = "none"  # 'none', 'width', 'height', 'percentage'
    resize_value: int = 100
    overwrite_original: bool = False

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ExportConfig':
        """Create from dictionary."""
        return cls(**data)

    def to_json(self) -> str:
        """Convert to JSON string."""
        return json.dumps(self.to_dict(), indent=2)

    @classmethod
    def from_json(cls, json_str: str) -> 'ExportConfig':
        """Create from JSON string."""
        data = json.loads(json_str)
        return cls.from_dict(data)

    def copy(self) -> 'ExportConfig':
        """Create a copy of this configuration."""
        return ExportConfig.from_dict(self.to_dict())

    def validate(self) -> bool:
        """Validate configuration settings."""
        # Validate naming rule
        if self.naming_rule not in ['original', 'prefix', 'suffix']:
            return False

        # Validate output format
        if self.output_format not in ['JPEG', 'PNG']:
            return False

        # Validate JPEG quality
        if not (1 <= self.jpeg_quality <= 100):
            return False

        # Validate resize option
        if self.resize_option not in ['none', 'width', 'height', 'percentage']:
            return False

        # Validate resize value
        if self.resize_value <= 0:
            return False

        # Validate output folder
        if not self.output_folder:
            return False

        if not os.path.exists(self.output_folder):
            return False

        return True

    def get_output_filename(self, original_filename: str) -> str:
        """
        Generate output filename based on naming rule.

        Args:
            original_filename: Original filename without extension

        Returns:
            Output filename
        """
        name, ext = os.path.splitext(original_filename)

        if self.naming_rule == 'original':
            return f"{name}{ext}"
        elif self.naming_rule == 'prefix':
            return f"{self.prefix}{name}{ext}"
        elif self.naming_rule == 'suffix':
            return f"{name}{self.suffix}{ext}"
        else:
            return f"{name}{ext}"

    def get_output_path(self, original_path: str) -> str:
        """
        Generate complete output path.

        Args:
            original_path: Original file path

        Returns:
            Complete output file path
        """
        original_filename = os.path.basename(original_path)
        output_filename = self.get_output_filename(original_filename)
        return os.path.join(self.output_folder, output_filename)

    def calculate_output_size(self, original_size: tuple) -> tuple:
        """
        Calculate output image size based on resize settings.

        Args:
            original_size: Original image size (width, height)

        Returns:
            Output image size (width, height)
        """
        if self.resize_option == 'none':
            return original_size

        original_width, original_height = original_size
        aspect_ratio = original_width / original_height

        if self.resize_option == 'width':
            new_width = self.resize_value
            new_height = int(new_width / aspect_ratio)
        elif self.resize_option == 'height':
            new_height = self.resize_value
            new_width = int(new_height * aspect_ratio)
        elif self.resize_option == 'percentage':
            new_width = int(original_width * self.resize_value / 100)
            new_height = int(original_height * self.resize_value / 100)
        else:
            return original_size

        return (new_width, new_height)