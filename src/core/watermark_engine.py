"""
Advanced watermark rendering engine for PhotoWatermark.
"""
import math
from typing import Tuple, Optional
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
import numpy as np
from models.watermark_config import WatermarkConfig


class WatermarkEngine:
    """Advanced watermark rendering with enhanced features."""

    def __init__(self):
        """Initialize the watermark engine."""
        self.font_cache = {}

    def get_font(self, config: WatermarkConfig, base_size: int = 24) -> ImageFont.ImageFont:
        """
        Get font object with caching.

        Args:
            config: Watermark configuration
            base_size: Base font size

        Returns:
            PIL Font object
        """
        font_key = f"{config.font_family}_{config.font_size}_{config.font_bold}_{config.font_italic}"

        if font_key not in self.font_cache:
            try:
                # Try to load the requested font
                font = ImageFont.truetype(config.font_family, config.font_size)
            except:
                try:
                    # Fallback to Arial
                    font = ImageFont.truetype("arial.ttf", config.font_size)
                except:
                    # Final fallback to default font
                    font = ImageFont.load_default()

            self.font_cache[font_key] = font

        return self.font_cache[font_key]

    def create_text_watermark(self, config: WatermarkConfig, image_size: Tuple[int, int]) -> Image.Image:
        """
        Create text watermark layer.

        Args:
            config: Watermark configuration
            image_size: Base image size

        Returns:
            Text watermark layer
        """
        # Create transparent layer
        layer = Image.new('RGBA', image_size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(layer)

        # Get font
        font = self.get_font(config)

        # Calculate text size
        bbox = draw.textbbox((0, 0), config.text_content, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]

        # Calculate position
        pos_x, pos_y = config.get_position_pixels(image_size, (text_width, text_height))

        # Apply shadow effect
        if config.shadow_enabled:
            self._apply_shadow_effect(draw, config, font, pos_x, pos_y)

        # Apply stroke effect
        if config.stroke_enabled:
            self._apply_stroke_effect(draw, config, font, pos_x, pos_y)

        # Draw main text
        text_color = (*config.text_color, int(255 * config.text_opacity))
        draw.text((pos_x, pos_y), config.text_content, font=font, fill=text_color)

        # Apply rotation
        if config.rotation != 0:
            layer = self._rotate_layer(layer, config.rotation)

        return layer

    def _apply_shadow_effect(self, draw: ImageDraw.Draw, config: WatermarkConfig,
                           font: ImageFont.ImageFont, x: int, y: int):
        """Apply shadow effect to text."""
        shadow_x = x + config.shadow_offset[0]
        shadow_y = y + config.shadow_offset[1]

        # Calculate shadow opacity
        shadow_opacity = int(255 * config.text_opacity * 0.6)
        shadow_color = (*config.shadow_color, shadow_opacity)

        # Apply blur if specified
        if config.shadow_blur > 0:
            # Create temporary layer for shadow
            temp_layer = Image.new('RGBA', draw.im.size, (0, 0, 0, 0))
            temp_draw = ImageDraw.Draw(temp_layer)
            temp_draw.text((shadow_x, shadow_y), config.text_content, font=font, fill=shadow_color)

            # Apply blur
            temp_layer = temp_layer.filter(ImageFilter.GaussianBlur(config.shadow_blur))

            # Composite back to main layer
            draw.bitmap((0, 0), temp_layer.convert('1'), fill=shadow_color)
        else:
            draw.text((shadow_x, shadow_y), config.text_content, font=font, fill=shadow_color)

    def _apply_stroke_effect(self, draw: ImageDraw.Draw, config: WatermarkConfig,
                           font: ImageFont.ImageFont, x: int, y: int):
        """Apply stroke effect to text."""
        stroke_color = (*config.stroke_color, int(255 * config.text_opacity))
        stroke_width = config.stroke_width

        # Draw stroke outline
        for offset_x in range(-stroke_width, stroke_width + 1):
            for offset_y in range(-stroke_width, stroke_width + 1):
                if offset_x == 0 and offset_y == 0:
                    continue
                # Only draw if within stroke radius
                if math.sqrt(offset_x**2 + offset_y**2) <= stroke_width:
                    draw.text(
                        (x + offset_x, y + offset_y),
                        config.text_content,
                        font=font,
                        fill=stroke_color
                    )

    def _rotate_layer(self, layer: Image.Image, angle: float) -> Image.Image:
        """Rotate layer with proper handling of transparency."""
        # Rotate and expand to fit
        rotated = layer.rotate(angle, expand=True, fillcolor=(0, 0, 0, 0))

        return rotated

    def create_image_watermark(self, config: WatermarkConfig, image_size: Tuple[int, int]) -> Image.Image:
        """
        Create image watermark layer.

        Args:
            config: Watermark configuration
            image_size: Base image size

        Returns:
            Image watermark layer
        """
        try:
            # Load watermark image
            watermark = Image.open(config.watermark_image_path)
            if watermark.mode != 'RGBA':
                watermark = watermark.convert('RGBA')

            # Scale watermark
            if config.watermark_scale != 1.0:
                new_size = (
                    int(watermark.size[0] * config.watermark_scale),
                    int(watermark.size[1] * config.watermark_scale)
                )
                watermark = watermark.resize(new_size, Image.Resampling.LANCZOS)

            # Apply transparency
            if config.image_opacity < 1.0:
                alpha = watermark.split()[-1]
                alpha = ImageEnhance.Brightness(alpha).enhance(config.image_opacity)
                watermark.putalpha(alpha)

            # Apply rotation
            if config.rotation != 0:
                watermark = self._rotate_layer(watermark, config.rotation)

            # Create transparent layer for positioning
            layer = Image.new('RGBA', image_size, (0, 0, 0, 0))

            # Calculate position
            pos_x, pos_y = config.get_position_pixels(image_size, watermark.size)

            # Paste watermark
            layer.paste(watermark, (pos_x, pos_y), watermark)

            return layer

        except Exception as e:
            print(f"Error creating image watermark: {e}")
            return Image.new('RGBA', image_size, (0, 0, 0, 0))

    def apply_watermark_blend(self, base_image: Image.Image, watermark_layer: Image.Image,
                            blend_mode: str = 'normal') -> Image.Image:
        """
        Apply watermark with different blend modes.

        Args:
            base_image: Base image
            watermark_layer: Watermark layer
            blend_mode: Blend mode ('normal', 'multiply', 'overlay', 'soft_light')

        Returns:
            Combined image
        """
        if blend_mode == 'normal':
            # Simple alpha composite
            result = Image.alpha_composite(base_image, watermark_layer)
        elif blend_mode == 'multiply':
            result = self._blend_multiply(base_image, watermark_layer)
        elif blend_mode == 'overlay':
            result = self._blend_overlay(base_image, watermark_layer)
        elif blend_mode == 'soft_light':
            result = self._blend_soft_light(base_image, watermark_layer)
        else:
            result = Image.alpha_composite(base_image, watermark_layer)

        return result

    def _blend_multiply(self, base: Image.Image, overlay: Image.Image) -> Image.Image:
        """Multiply blend mode."""
        base_array = np.array(base).astype(np.float32) / 255.0
        overlay_array = np.array(overlay).astype(np.float32) / 255.0

        # Multiply blend
        result_array = base_array * overlay_array

        # Handle alpha channel
        if base_array.shape[2] == 4:
            alpha = overlay_array[:, :, 3]
            result_array[:, :, 3] = alpha

        result_array = (result_array * 255).astype(np.uint8)
        return Image.fromarray(result_array)

    def _blend_overlay(self, base: Image.Image, overlay: Image.Image) -> Image.Image:
        """Overlay blend mode."""
        base_array = np.array(base).astype(np.float32) / 255.0
        overlay_array = np.array(overlay).astype(np.float32) / 255.0

        # Overlay blend
        result_array = np.where(base_array < 0.5,
                               2 * base_array * overlay_array,
                               1 - 2 * (1 - base_array) * (1 - overlay_array))

        # Handle alpha channel
        if base_array.shape[2] == 4:
            alpha = overlay_array[:, :, 3]
            result_array[:, :, 3] = alpha

        result_array = (result_array * 255).astype(np.uint8)
        return Image.fromarray(result_array)

    def _blend_soft_light(self, base: Image.Image, overlay: Image.Image) -> Image.Image:
        """Soft light blend mode."""
        base_array = np.array(base).astype(np.float32) / 255.0
        overlay_array = np.array(overlay).astype(np.float32) / 255.0

        # Soft light blend
        result_array = base_array + (2 * overlay_array - 1) * (base_array - base_array**2)

        # Handle alpha channel
        if base_array.shape[2] == 4:
            alpha = overlay_array[:, :, 3]
            result_array[:, :, 3] = alpha

        result_array = (result_array * 255).astype(np.uint8)
        return Image.fromarray(result_array)

    def create_watermark_preview(self, base_image: Image.Image, config: WatermarkConfig,
                                preview_size: Tuple[int, int] = (400, 300)) -> Image.Image:
        """
        Create preview image with watermark.

        Args:
            base_image: Base image
            config: Watermark configuration
            preview_size: Preview size

        Returns:
            Preview image with watermark
        """
        # Resize base image for preview
        base_image = base_image.copy()
        base_image.thumbnail(preview_size, Image.Resampling.LANCZOS)

        # Convert to RGBA if needed
        if base_image.mode != 'RGBA':
            base_image = base_image.convert('RGBA')

        # Create watermark layer
        if config.type == 'text':
            watermark_layer = self.create_text_watermark(config, base_image.size)
        elif config.type == 'image':
            watermark_layer = self.create_image_watermark(config, base_image.size)
        else:
            return base_image

        # Apply watermark
        result = self.apply_watermark_blend(base_image, watermark_layer)

        return result

    def clear_font_cache(self):
        """Clear font cache."""
        self.font_cache.clear()