"""
Core image processing functionality for PhotoWatermark.
"""
import os
from typing import Tuple, Optional, List
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
import numpy as np
from pathlib import Path
from models.image_info import ImageInfo
from models.watermark_config import WatermarkConfig
from models.export_config import ExportConfig


class ImageProcessor:
    """Handles image processing operations."""

    SUPPORTED_INPUT_FORMATS = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.tif'}
    SUPPORTED_OUTPUT_FORMATS = {'JPEG', 'PNG'}

    @staticmethod
    def is_supported_format(file_path: str) -> bool:
        """Check if file format is supported."""
        return Path(file_path).suffix.lower() in ImageProcessor.SUPPORTED_INPUT_FORMATS

    @staticmethod
    def load_image(file_path: str) -> Optional[Image.Image]:
        """
        Load image from file.

        Args:
            file_path: Path to image file

        Returns:
            PIL Image object or None if failed
        """
        try:
            image = Image.open(file_path)
            # Convert to RGBA if not already
            if image.mode != 'RGBA':
                image = image.convert('RGBA')
            return image
        except Exception as e:
            print(f"Error loading image {file_path}: {e}")
            return None

    @staticmethod
    def save_image(image: Image.Image, output_path: str, export_config: ExportConfig) -> bool:
        """
        Save image with export configuration.

        Args:
            image: PIL Image object
            output_path: Output file path
            export_config: Export configuration

        Returns:
            True if successful, False otherwise
        """
        try:
            # Calculate output size
            output_size = export_config.calculate_output_size(image.size)
            if output_size != image.size:
                image = image.resize(output_size, Image.Resampling.LANCZOS)

            # Convert mode based on format
            if export_config.output_format == 'JPEG':
                # JPEG doesn't support transparency
                if image.mode == 'RGBA':
                    background = Image.new('RGB', image.size, (255, 255, 255))
                    background.paste(image, mask=image.split()[-1])
                    image = background
                else:
                    image = image.convert('RGB')

                # Save with quality settings
                image.save(output_path, format='JPEG', quality=export_config.jpeg_quality)
            elif export_config.output_format == 'PNG':
                image.save(output_path, format='PNG')

            return True

        except Exception as e:
            print(f"Error saving image {output_path}: {e}")
            return False

    @staticmethod
    def apply_text_watermark(image: Image.Image, config: WatermarkConfig) -> Image.Image:
        """
        Apply text watermark to image.

        Args:
            image: Base image
            config: Watermark configuration

        Returns:
            Image with watermark applied
        """
        try:
            # Create font
            font_size = max(12, int(config.font_size * (min(image.size) / 1000)))
            try:
                font = ImageFont.truetype(config.font_family, font_size)
            except:
                font = ImageFont.load_default()

            # Create temporary text layer to calculate size
            temp_draw = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
            bbox = temp_draw.textbbox((0, 0), config.text_content, font=font)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]

            # Create text layer with transparency
            text_layer = Image.new('RGBA', (text_width + 20, text_height + 20), (0, 0, 0, 0))
            text_draw = ImageDraw.Draw(text_layer)

            # Draw text with effects on text layer
            text_position = (10, 10)  # Center with padding

            # Apply shadow if enabled
            if config.shadow_enabled:
                shadow_offset = config.shadow_offset
                shadow_color = (*config.shadow_color, int(255 * config.text_opacity * 0.5))

                shadow_x = text_position[0] + shadow_offset[0]
                shadow_y = text_position[1] + shadow_offset[1]

                text_draw.text(
                    (shadow_x, shadow_y),
                    config.text_content,
                    font=font,
                    fill=shadow_color
                )

            # Apply stroke if enabled
            if config.stroke_enabled:
                stroke_width = config.stroke_width
                stroke_color = (*config.stroke_color, int(255 * config.text_opacity))

                # Draw stroke outline
                for offset_x in range(-stroke_width, stroke_width + 1):
                    for offset_y in range(-stroke_width, stroke_width + 1):
                        if offset_x == 0 and offset_y == 0:
                            continue
                        stroke_x = text_position[0] + offset_x
                        stroke_y = text_position[1] + offset_y
                        text_draw.text(
                            (stroke_x, stroke_y),
                            config.text_content,
                            font=font,
                            fill=stroke_color
                        )

            # Draw main text
            text_color = (*config.text_color, int(255 * config.text_opacity))
            text_draw.text(
                text_position,
                config.text_content,
                font=font,
                fill=text_color
            )

            # Apply rotation if needed
            if config.rotation != 0:
                text_layer = text_layer.rotate(config.rotation, expand=True, fillcolor=(0, 0, 0, 0))

            # Calculate position on main image
            final_position = config.get_position_pixels(image.size, text_layer.size)

            # Create result and composite text layer
            result = image.copy()
            result.paste(text_layer, final_position, text_layer)

            return result

        except Exception as e:
            print(f"Error applying text watermark: {e}")
            return image

    @staticmethod
    def apply_image_watermark(image: Image.Image, config: WatermarkConfig) -> Image.Image:
        """
        Apply image watermark to base image.

        Args:
            image: Base image
            config: Watermark configuration

        Returns:
            Image with watermark applied
        """
        try:
            # Load watermark image
            watermark = ImageProcessor.load_image(config.watermark_image_path)
            if watermark is None:
                return image

            # Scale watermark
            if config.watermark_scale != 1.0:
                new_size = (
                    int(watermark.size[0] * config.watermark_scale),
                    int(watermark.size[1] * config.watermark_scale)
                )
                watermark = watermark.resize(new_size, Image.Resampling.LANCZOS)

            # Apply transparency
            if config.image_opacity < 1.0:
                watermark = watermark.copy()
                alpha = watermark.split()[-1]
                alpha = ImageEnhance.Brightness(alpha).enhance(config.image_opacity)
                watermark.putalpha(alpha)

            # Apply rotation
            if config.rotation != 0:
                watermark = watermark.rotate(config.rotation, expand=True, fillcolor=(0, 0, 0, 0))

            # Position watermark
            position = config.get_position_pixels(image.size, watermark.size)

            # Create result with transparency
            result = image.copy()
            result.paste(watermark, position, watermark)

            return result

        except Exception as e:
            print(f"Error applying image watermark: {e}")
            return image

    @staticmethod
    def apply_watermark(image: Image.Image, config: WatermarkConfig) -> Image.Image:
        """
        Apply watermark based on configuration.

        Args:
            image: Base image
            config: Watermark configuration

        Returns:
            Image with watermark applied
        """
        if not config.validate():
            return image

        if config.type == 'text':
            return ImageProcessor.apply_text_watermark(image, config)
        elif config.type == 'image':
            return ImageProcessor.apply_image_watermark(image, config)
        else:
            return image

    @staticmethod
    def create_thumbnail(image_path: str, size: Tuple[int, int] = (100, 100)) -> Optional[Image.Image]:
        """
        Create thumbnail from image file.

        Args:
            image_path: Path to image file
            size: Thumbnail size

        Returns:
            Thumbnail image or None if failed
        """
        try:
            with Image.open(image_path) as img:
                img.thumbnail(size, Image.Resampling.LANCZOS)
                return img.copy()
        except Exception as e:
            print(f"Error creating thumbnail: {e}")
            return None

    @staticmethod
    def create_preview(image_path: str, size: Tuple[int, int] = (400, 300)) -> Optional[Image.Image]:
        """
        Create preview from image file.

        Args:
            image_path: Path to image file
            size: Preview size

        Returns:
            Preview image or None if failed
        """
        try:
            with Image.open(image_path) as img:
                # Calculate aspect ratio
                aspect_ratio = img.width / img.height
                if aspect_ratio > size[0] / size[1]:
                    new_width = size[0]
                    new_height = int(size[0] / aspect_ratio)
                else:
                    new_height = size[1]
                    new_width = int(size[1] * aspect_ratio)

                return img.resize((new_width, new_height), Image.Resampling.LANCZOS)
        except Exception as e:
            print(f"Error creating preview: {e}")
            return None

    @staticmethod
    def get_image_info(image_path: str) -> dict:
        """
        Get image information.

        Args:
            image_path: Path to image file

        Returns:
            Dictionary with image information
        """
        try:
            with Image.open(image_path) as img:
                return {
                    'format': img.format,
                    'size': img.size,
                    'mode': img.mode,
                    'file_size': os.path.getsize(image_path),
                    'has_transparency': img.mode in ('RGBA', 'LA') or 'transparency' in img.info
                }
        except Exception as e:
            print(f"Error getting image info: {e}")
            return {}

    @staticmethod
    def batch_process_images(image_list: List[ImageInfo], config: WatermarkConfig,
                            export_config: ExportConfig, progress_callback=None) -> List[bool]:
        """
        Process multiple images with watermark.

        Args:
            image_list: List of ImageInfo objects
            config: Watermark configuration
            export_config: Export configuration
            progress_callback: Optional progress callback function

        Returns:
            List of success status for each image
        """
        results = []
        total = len(image_list)

        for i, image_info in enumerate(image_list):
            try:
                # Load image
                image = ImageProcessor.load_image(image_info.file_path)
                if image is None:
                    results.append(False)
                    continue

                # Apply watermark
                watermarked = ImageProcessor.apply_watermark(image, config)

                # Generate output path
                output_path = export_config.get_output_path(image_info.file_path)

                # Save image
                success = ImageProcessor.save_image(watermarked, output_path, export_config)
                results.append(success)

            except Exception as e:
                print(f"Error processing {image_info.file_path}: {e}")
                results.append(False)

            # Update progress
            if progress_callback:
                progress = ((i + 1) / total) * 100
                progress_callback(progress)

        return results