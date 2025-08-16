"""
Configuration Manager for ML Workflow Manager

Handles loading, saving, and managing application configuration settings.
Supports configuration validation, defaults, and import/export functionality.
"""

import json
import os
from typing import Any, Dict, Optional, Union
from pathlib import Path


class ConfigManager:
    """Manages application configuration settings with validation and persistence."""
    
    def __init__(self, config_file: str = "config.json"):
        """Initialize the configuration manager.
        
        Args:
            config_file: Path to the configuration file
        """
        self.config_file = Path(config_file)
        self.config = self._load_default_config()
        self.load_config()
    
    def _load_default_config(self) -> Dict[str, Any]:
        """Load default configuration settings.
        
        Returns:
            Dictionary containing default configuration values
        """
        return {
            "ui": {
                "theme": "light",
                "window_width": 1400,
                "window_height": 900,
                "auto_save": True,
                "notifications": True
            },
            "workflow": {
                "auto_save_interval": 300,  # 5 minutes
                "max_history": 50,
                "parallel_execution": False,
                "timeout": 3600  # 1 hour
            },
            "data": {
                "default_data_path": "./data",
                "supported_formats": [".csv", ".xlsx", ".json", ".parquet"],
                "max_file_size": 100 * 1024 * 1024,  # 100MB
                "validation_strict": True
            },
            "ml": {
                "default_algorithm": "random_forest",
                "cross_validation_folds": 5,
                "random_state": 42,
                "test_size": 0.2,
                "max_iterations": 1000
            },
            "logging": {
                "level": "INFO",
                "file_logging": True,
                "console_logging": True,
                "max_log_size": 10 * 1024 * 1024,  # 10MB
                "backup_count": 5
            },
            "security": {
                "audit_logging": True,
                "user_authentication": False,
                "encryption": False,
                "session_timeout": 1800  # 30 minutes
            }
        }
    
    def load_config(self) -> bool:
        """Load configuration from file.
        
        Returns:
            True if configuration loaded successfully, False otherwise
        """
        try:
            if self.config_file.exists():
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    file_config = json.load(f)
                    self.config = self._merge_configs(self.config, file_config)
                return True
            else:
                # Create default config file
                self.save_config()
                return True
        except (json.JSONDecodeError, IOError) as e:
            print(f"Error loading config: {e}")
            return False
    
    def save_config(self) -> bool:
        """Save current configuration to file.
        
        Returns:
            True if configuration saved successfully, False otherwise
        """
        try:
            # Ensure directory exists
            self.config_file.parent.mkdir(parents=True, exist_ok=True)
            
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=2, ensure_ascii=False)
            return True
        except IOError as e:
            print(f"Error saving config: {e}")
            return False
    
    def _merge_configs(self, default: Dict[str, Any], 
                       override: Dict[str, Any]) -> Dict[str, Any]:
        """Merge configuration dictionaries recursively.
        
        Args:
            default: Default configuration dictionary
            override: Override configuration dictionary
            
        Returns:
            Merged configuration dictionary
        """
        result = default.copy()
        
        for key, value in override.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = self._merge_configs(result[key], value)
            else:
                result[key] = value
        
        return result
    
    def get_config(self, key: str, default: Any = None) -> Any:
        """Get configuration value by key.
        
        Args:
            key: Configuration key (supports dot notation like 'ui.theme')
            default: Default value if key not found
            
        Returns:
            Configuration value or default
        """
        keys = key.split('.')
        value = self.config
        
        try:
            for k in keys:
                value = value[k]
            return value
        except (KeyError, TypeError):
            return default
    
    def set_config(self, key: str, value: Any) -> bool:
        """Set configuration value by key.
        
        Args:
            key: Configuration key (supports dot notation like 'ui.theme')
            value: Value to set
            
        Returns:
            True if value set successfully, False otherwise
        """
        keys = key.split('.')
        config = self.config
        
        try:
            # Navigate to the parent of the target key
            for k in keys[:-1]:
                if k not in config:
                    config[k] = {}
                config = config[k]
            
            # Set the value
            config[keys[-1]] = value
            return True
        except (KeyError, TypeError):
            return False
    
    def update_config(self, updates: Dict[str, Any]) -> bool:
        """Update multiple configuration values at once.
        
        Args:
            updates: Dictionary of key-value pairs to update
            
        Returns:
            True if all updates successful, False otherwise
        """
        success = True
        for key, value in updates.items():
            if not self.set_config(key, value):
                success = False
        return success
    
    def validate_config(self) -> Dict[str, str]:
        """Validate current configuration.
        
        Returns:
            Dictionary of validation errors (empty if valid)
        """
        errors = {}
        
        # Validate UI settings
        if not isinstance(self.get_config('ui.window_width'), int):
            errors['ui.window_width'] = 'Must be an integer'
        if not isinstance(self.get_config('ui.window_height'), int):
            errors['ui.window_height'] = 'Must be an integer'
        
        # Validate workflow settings
        if self.get_config('workflow.auto_save_interval', 0) <= 0:
            errors['workflow.auto_save_interval'] = 'Must be positive'
        
        # Validate ML settings
        if self.get_config('ml.cross_validation_folds', 0) < 2:
            errors['ml.cross_validation_folds'] = 'Must be at least 2'
        
        return errors
    
    def reset_to_defaults(self) -> bool:
        """Reset configuration to default values.
        
        Returns:
            True if reset successful, False otherwise
        """
        self.config = self._load_default_config()
        return self.save_config()
    
    def export_config(self, filepath: str) -> bool:
        """Export current configuration to a file.
        
        Args:
            filepath: Path to export configuration to
            
        Returns:
            True if export successful, False otherwise
        """
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=2, ensure_ascii=False)
            return True
        except IOError as e:
            print(f"Error exporting config: {e}")
            return False
    
    def import_config(self, filepath: str) -> bool:
        """Import configuration from a file.
        
        Args:
            filepath: Path to import configuration from
            
        Returns:
            True if import successful, False otherwise
        """
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                imported_config = json.load(f)
            
            self.config = self._merge_configs(self.config, imported_config)
            return self.save_config()
        except (json.JSONDecodeError, IOError) as e:
            print(f"Error importing config: {e}")
            return False
    
    def get_all_config(self) -> Dict[str, Any]:
        """Get all configuration values.
        
        Returns:
            Complete configuration dictionary
        """
        return self.config.copy()
    
    def has_config(self, key: str) -> bool:
        """Check if configuration key exists.
        
        Args:
            key: Configuration key to check
            
        Returns:
            True if key exists, False otherwise
        """
        try:
            keys = key.split('.')
            value = self.config
            
            for k in keys:
                value = value[k]
            return True
        except (KeyError, TypeError):
            return False
