"""
Configuration management for PhotoWatermark.
"""
import json
import os
from typing import Dict, Any, Optional, List
from pathlib import Path
from models.watermark_config import WatermarkConfig
from models.export_config import ExportConfig
from models.application_state import ApplicationState


class ConfigManager:
    """Manages application configuration and templates."""

    def __init__(self):
        """Initialize configuration manager."""
        self.config_dir = Path.home() / ".photowatermark"
        self.config_file = self.config_dir / "config.json"
        self.templates_dir = self.config_dir / "templates"
        self.temp_dir = self.config_dir / "temp"

        # Ensure directories exist
        self._ensure_directories()

    def _ensure_directories(self):
        """Ensure configuration directories exist."""
        try:
            self.config_dir.mkdir(exist_ok=True)
            self.templates_dir.mkdir(exist_ok=True)
            self.temp_dir.mkdir(exist_ok=True)
        except Exception as e:
            print(f"Error creating config directories: {e}")

    def save_application_state(self, app_state: ApplicationState) -> bool:
        """
        Save complete application state.

        Args:
            app_state: ApplicationState object

        Returns:
            True if successful, False otherwise
        """
        try:
            config_data = {
                'watermark_config': app_state.watermark_config.to_dict(),
                'export_config': app_state.export_config.to_dict(),
                'templates': app_state.templates,
                'version': '1.0'
            }

            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config_data, f, indent=2, ensure_ascii=False)

            return True

        except Exception as e:
            print(f"Error saving application state: {e}")
            return False

    def load_application_state(self, app_state: ApplicationState) -> bool:
        """
        Load application state from file.

        Args:
            app_state: ApplicationState object to populate

        Returns:
            True if successful, False otherwise
        """
        try:
            if not self.config_file.exists():
                return False

            with open(self.config_file, 'r', encoding='utf-8') as f:
                config_data = json.load(f)

            # Load watermark config
            if 'watermark_config' in config_data:
                app_state.watermark_config = WatermarkConfig.from_dict(
                    config_data['watermark_config']
                )

            # Load export config
            if 'export_config' in config_data:
                app_state.export_config = ExportConfig.from_dict(
                    config_data['export_config']
                )

            # Load templates
            if 'templates' in config_data:
                app_state.templates = config_data['templates']

            return True

        except Exception as e:
            print(f"Error loading application state: {e}")
            return False

    def save_template(self, name: str, watermark_config: WatermarkConfig,
                     export_config: Optional[ExportConfig] = None) -> bool:
        """
        Save a template.

        Args:
            name: Template name
            watermark_config: Watermark configuration
            export_config: Optional export configuration

        Returns:
            True if successful, False otherwise
        """
        try:
            template_data = {
                'name': name,
                'watermark_config': watermark_config.to_dict(),
                'export_config': export_config.to_dict() if export_config else None,
                'created_at': str(Path(self.config_file).stat().st_ctime),
                'version': '1.0'
            }

            template_file = self.templates_dir / f"{name}.json"
            with open(template_file, 'w', encoding='utf-8') as f:
                json.dump(template_data, f, indent=2, ensure_ascii=False)

            return True

        except Exception as e:
            print(f"Error saving template '{name}': {e}")
            return False

    def load_template(self, name: str) -> Optional[Dict[str, Any]]:
        """
        Load a template.

        Args:
            name: Template name

        Returns:
            Template data or None if not found
        """
        try:
            template_file = self.templates_dir / f"{name}.json"
            if not template_file.exists():
                return None

            with open(template_file, 'r', encoding='utf-8') as f:
                return json.load(f)

        except Exception as e:
            print(f"Error loading template '{name}': {e}")
            return None

    def delete_template(self, name: str) -> bool:
        """
        Delete a template.

        Args:
            name: Template name

        Returns:
            True if successful, False otherwise
        """
        try:
            template_file = self.templates_dir / f"{name}.json"
            if template_file.exists():
                template_file.unlink()
                return True
            return False

        except Exception as e:
            print(f"Error deleting template '{name}': {e}")
            return False

    def get_template_names(self) -> List[str]:
        """
        Get list of available template names.

        Returns:
            List of template names
        """
        try:
            template_files = list(self.templates_dir.glob("*.json"))
            return [f.stem for f in template_files]

        except Exception as e:
            print(f"Error getting template names: {e}")
            return []

    def rename_template(self, old_name: str, new_name: str) -> bool:
        """
        Rename a template.

        Args:
            old_name: Current template name
            new_name: New template name

        Returns:
            True if successful, False otherwise
        """
        try:
            old_file = self.templates_dir / f"{old_name}.json"
            new_file = self.templates_dir / f"{new_name}.json"

            if old_file.exists() and not new_file.exists():
                old_file.rename(new_file)
                return True

            return False

        except Exception as e:
            print(f"Error renaming template from '{old_name}' to '{new_name}': {e}")
            return False

    def export_template(self, name: str, export_path: str) -> bool:
        """
        Export template to external file.

        Args:
            name: Template name
            export_path: Export file path

        Returns:
            True if successful, False otherwise
        """
        try:
            template_data = self.load_template(name)
            if template_data is None:
                return False

            with open(export_path, 'w', encoding='utf-8') as f:
                json.dump(template_data, f, indent=2, ensure_ascii=False)

            return True

        except Exception as e:
            print(f"Error exporting template '{name}': {e}")
            return False

    def import_template(self, import_path: str) -> Optional[str]:
        """
        Import template from external file.

        Args:
            import_path: Import file path

        Returns:
            Template name if successful, None otherwise
        """
        try:
            with open(import_path, 'r', encoding='utf-8') as f:
                template_data = json.load(f)

            name = template_data.get('name', 'imported_template')
            name = self._get_unique_template_name(name)

            # Save imported template
            if self.save_template(name,
                                WatermarkConfig.from_dict(template_data['watermark_config']),
                                ExportConfig.from_dict(template_data['export_config']) if template_data.get('export_config') else None):
                return name

            return None

        except Exception as e:
            print(f"Error importing template from '{import_path}': {e}")
            return None

    def _get_unique_template_name(self, base_name: str) -> str:
        """
        Get unique template name by adding suffix if needed.

        Args:
            base_name: Base template name

        Returns:
            Unique template name
        """
        if not (self.templates_dir / f"{base_name}.json").exists():
            return base_name

        counter = 1
        while True:
            new_name = f"{base_name}_{counter}"
            if not (self.templates_dir / f"{new_name}.json").exists():
                return new_name
            counter += 1

    def create_default_templates(self) -> bool:
        """
        Create default templates if they don't exist.

        Returns:
            True if successful, False otherwise
        """
        try:
            default_templates = [
                {
                    'name': 'copyright',
                    'config': WatermarkConfig(
                        type='text',
                        text_content='© 2024 Your Name',
                        font_family='Arial',
                        font_size=20,
                        text_color=(255, 255, 255),
                        text_opacity=0.7,
                        position=(0.5, 0.95),
                        shadow_enabled=True
                    )
                },
                {
                    'name': 'confidential',
                    'config': WatermarkConfig(
                        type='text',
                        text_content='CONFIDENTIAL',
                        font_family='Arial',
                        font_size=30,
                        font_bold=True,
                        text_color=(255, 0, 0),
                        text_opacity=0.8,
                        position=(0.5, 0.5),
                        rotation=45
                    )
                },
                {
                    'name': 'sample',
                    'config': WatermarkConfig(
                        type='text',
                        text_content='SAMPLE',
                        font_family='Arial',
                        font_size=25,
                        text_color=(128, 128, 128),
                        text_opacity=0.6,
                        position=(0.5, 0.1)
                    )
                }
            ]

            for template_data in default_templates:
                if not (self.templates_dir / f"{template_data['name']}.json").exists():
                    self.save_template(template_data['name'], template_data['config'])

            return True

        except Exception as e:
            print(f"Error creating default templates: {e}")
            return False

    def get_temp_file_path(self, prefix: str = "temp", extension: str = ".tmp") -> str:
        """
        Get temporary file path.

        Args:
            prefix: File prefix
            extension: File extension

        Returns:
            Temporary file path
        """
        import uuid
        temp_name = f"{prefix}_{uuid.uuid4().hex[:8]}{extension}"
        return str(self.temp_dir / temp_name)

    def cleanup_temp_files(self):
        """Clean up temporary files."""
        try:
            for temp_file in self.temp_dir.glob("*"):
                temp_file.unlink()
        except Exception as e:
            print(f"Error cleaning up temp files: {e}")

    def backup_config(self, backup_path: str) -> bool:
        """
        Backup configuration files.

        Args:
            backup_path: Backup file path

        Returns:
            True if successful, False otherwise
        """
        try:
            import shutil
            if self.config_dir.exists():
                shutil.make_archive(backup_path, 'zip', self.config_dir)
                return True
            return False

        except Exception as e:
            print(f"Error backing up config: {e}")
            return False

    def restore_config(self, backup_path: str) -> bool:
        """
        Restore configuration from backup.

        Args:
            backup_path: Backup file path

        Returns:
            True if successful, False otherwise
        """
        try:
            import shutil
            if os.path.exists(backup_path):
                # Remove existing config
                if self.config_dir.exists():
                    shutil.rmtree(self.config_dir)

                # Extract backup
                shutil.unpack_archive(backup_path, self.config_dir.parent)
                return True

            return False

        except Exception as e:
            print(f"Error restoring config: {e}")
            return False