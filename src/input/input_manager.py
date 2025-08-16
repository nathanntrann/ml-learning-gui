"""
Input Manager Module
===================

This module handles all user input operations and data collection for the ML workflow.
It serves as the primary interface for user interactions and data input validation.

Author: ML Workflow Team
Date: 2024
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from typing import Dict, List, Any, Optional, Tuple
import json
import os
from datetime import datetime
import pandas as pd
import numpy as np


class InputManager:
    """
    Manages all user input operations and data collection for the ML workflow.
    
    This class is responsible for:
    - Validating user input data
    - Collecting data from various sources
    - Managing data quality checks
    - Handling file uploads and data imports
    - Providing input validation feedback
    """
    
    def __init__(self, root: tk.Tk, audit_logger):
        """
        Initialize the Input Manager.
        
        Args:
            root: The main tkinter root window
            audit_logger: Audit logger instance for tracking operations
        """
        self.root = root
        self.audit_logger = audit_logger
        self.data_sources = {}
        self.validation_rules = self._load_validation_rules()
        
    def _load_validation_rules(self) -> Dict[str, Any]:
        """Load validation rules for different data types."""
        return {
            'numeric': {
                'min_value': None,
                'max_value': None,
                'allow_negative': True,
                'allow_zero': True
            },
            'categorical': {
                'max_categories': 1000,
                'allow_empty': False
            },
            'text': {
                'max_length': 10000,
                'min_length': 0,
                'allow_special_chars': True
            },
            'date': {
                'format': '%Y-%m-%d',
                'min_date': '1900-01-01',
                'max_date': '2100-12-31'
            }
        }
        
    def validate_problem_definition(self, problem_data: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """
        Validate problem definition input data.
        
        Args:
            problem_data: Dictionary containing problem definition data
            
        Returns:
            Tuple of (is_valid, error_messages)
        """
        errors = []
        
        # Check if problem description is provided
        if not problem_data.get('description', '').strip():
            errors.append("Problem description is required")
            
        # Check if at least one metric is selected
        metrics = problem_data.get('metrics', {})
        if not any(metrics.values()):
            errors.append("At least one success metric must be selected")
            
        # Check ML suitability assessment
        if problem_data.get('ml_suitable') == 'unknown':
            errors.append("ML suitability assessment is required")
            
        is_valid = len(errors) == 0
        
        if is_valid:
            self.audit_logger.log_event("INPUT_VALIDATION", "Problem definition validation passed")
        else:
            self.audit_logger.log_event("INPUT_VALIDATION_ERROR", f"Problem definition validation failed: {errors}")
            
        return is_valid, errors
        
    def validate_data_work_input(self, data_work: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """
        Validate data work input data.
        
        Args:
            data_work: Dictionary containing data work configuration
            
        Returns:
            Tuple of (is_valid, error_messages)
        """
        errors = []
        
        # Check data sources
        if not data_work.get('data_sources'):
            errors.append("At least one data source must be selected")
            
        # Check data quality assessment
        quality = data_work.get('data_quality', {})
        required_fields = ['missing_values', 'duplicates', 'errors']
        for field in required_fields:
            if not quality.get(field) or quality.get(field) == 'unknown':
                errors.append(f"Data quality assessment for {field} is required")
                
        # Check feature engineering notes
        if not data_work.get('feature_engineering', '').strip():
            errors.append("Feature engineering notes are required")
            
        is_valid = len(errors) == 0
        
        if is_valid:
            self.audit_logger.log_event("INPUT_VALIDATION", "Data work validation passed")
        else:
            self.audit_logger.log_event("INPUT_VALIDATION_ERROR", f"Data work validation failed: {errors}")
            
        return is_valid, errors
        
    def validate_modeling_config(self, modeling_config: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """
        Validate modeling configuration input.
        
        Args:
            modeling_config: Dictionary containing modeling configuration
            
        Returns:
            Tuple of (is_valid, error_messages)
        """
        errors = []
        
        # Check if algorithms are selected
        if not modeling_config.get('algorithms'):
            errors.append("At least one algorithm must be selected")
            
        # Check validation strategy
        if not modeling_config.get('validation'):
            errors.append("Validation strategy must be selected")
            
        # Check parameters
        if not modeling_config.get('parameters', '').strip():
            errors.append("Model parameters must be specified")
            
        is_valid = len(errors) == 0
        
        if is_valid:
            self.audit_logger.log_event("INPUT_VALIDATION", "Modeling configuration validation passed")
        else:
            self.audit_logger.log_event("INPUT_VALIDATION_ERROR", f"Modeling configuration validation failed: {errors}")
            
        return is_valid, errors
        
    def validate_deployment_plan(self, deployment_plan: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """
        Validate deployment plan input.
        
        Args:
            deployment_plan: Dictionary containing deployment plan
            
        Returns:
            Tuple of (is_valid, error_messages)
        """
        errors = []
        
        # Check deployment method
        if not deployment_plan.get('method'):
            errors.append("Deployment method must be selected")
            
        # Check if at least one integration target is selected
        integrations = deployment_plan.get('integrations', {})
        if not any(integrations.values()):
            errors.append("At least one integration target must be selected")
            
        # Check infrastructure requirements
        if not deployment_plan.get('infrastructure', '').strip():
            errors.append("Infrastructure requirements must be specified")
            
        is_valid = len(errors) == 0
        
        if is_valid:
            self.audit_logger.log_event("INPUT_VALIDATION", "Deployment plan validation passed")
        else:
            self.audit_logger.log_event("INPUT_VALIDATION_ERROR", f"Deployment plan validation failed: {errors}")
            
        return is_valid, errors
        
    def validate_monitoring_config(self, monitoring_config: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """
        Validate monitoring configuration input.
        
        Args:
            monitoring_config: Dictionary containing monitoring configuration
            
        Returns:
            Tuple of (is_valid, error_messages)
        """
        errors = []
        
        # Check if performance tracking metrics are selected
        performance = monitoring_config.get('performance_tracking', {})
        if not any(performance.values()):
            errors.append("At least one performance tracking metric must be selected")
            
        # Check retraining strategy
        if not monitoring_config.get('retraining'):
            errors.append("Retraining strategy must be selected")
            
        # Check maintenance schedule
        if not monitoring_config.get('maintenance_schedule', '').strip():
            errors.append("Maintenance schedule must be specified")
            
        is_valid = len(errors) == 0
        
        if is_valid:
            self.audit_logger.log_event("INPUT_VALIDATION", "Monitoring configuration validation passed")
        else:
            self.audit_logger.log_event("INPUT_VALIDATION_ERROR", f"Monitoring configuration validation failed: {errors}")
            
        return is_valid, errors
        
    def collect_data_from_file(self, file_path: str) -> Optional[pd.DataFrame]:
        """
        Collect data from a file (CSV, Excel, etc.).
        
        Args:
            file_path: Path to the data file
            
        Returns:
            DataFrame containing the loaded data or None if failed
        """
        try:
            file_extension = os.path.splitext(file_path)[1].lower()
            
            if file_extension == '.csv':
                data = pd.read_csv(file_path)
            elif file_extension in ['.xlsx', '.xls']:
                data = pd.read_excel(file_path)
            elif file_extension == '.json':
                data = pd.read_json(file_path)
            elif file_extension == '.parquet':
                data = pd.read_parquet(file_path)
            else:
                raise ValueError(f"Unsupported file format: {file_extension}")
                
            self.audit_logger.log_event("DATA_COLLECTION", f"Data loaded from file: {file_path}")
            return data
            
        except Exception as e:
            self.audit_logger.log_event("DATA_COLLECTION_ERROR", f"Failed to load data from {file_path}: {str(e)}")
            return None
            
    def collect_data_from_database(self, connection_string: str, query: str) -> Optional[pd.DataFrame]:
        """
        Collect data from a database.
        
        Args:
            connection_string: Database connection string
            query: SQL query to execute
            
        Returns:
            DataFrame containing the query results or None if failed
        """
        try:
            # This would be implemented with actual database connection
            # For now, return a placeholder
            self.audit_logger.log_event("DATA_COLLECTION", f"Data collected from database with query: {query[:50]}...")
            return pd.DataFrame()  # Placeholder
            
        except Exception as e:
            self.audit_logger.log_event("DATA_COLLECTION_ERROR", f"Failed to collect data from database: {str(e)}")
            return None
            
    def collect_data_from_api(self, api_url: str, headers: Dict[str, str] = None) -> Optional[pd.DataFrame]:
        """
        Collect data from an API endpoint.
        
        Args:
            api_url: URL of the API endpoint
            headers: Optional headers for the API request
            
        Returns:
            DataFrame containing the API response data or None if failed
        """
        try:
            # This would be implemented with actual API calls
            # For now, return a placeholder
            self.audit_logger.log_event("DATA_COLLECTION", f"Data collected from API: {api_url}")
            return pd.DataFrame()  # Placeholder
            
        except Exception as e:
            self.audit_logger.log_event("DATA_COLLECTION_ERROR", f"Failed to collect data from API: {str(e)}")
            return None
            
    def validate_data_quality(self, data: pd.DataFrame) -> Dict[str, Any]:
        """
        Validate the quality of collected data.
        
        Args:
            data: DataFrame to validate
            
        Returns:
            Dictionary containing data quality metrics
        """
        try:
            quality_report = {
                'total_rows': len(data),
                'total_columns': len(data.columns),
                'missing_values': data.isnull().sum().to_dict(),
                'missing_percentage': (data.isnull().sum() / len(data) * 100).to_dict(),
                'duplicate_rows': data.duplicated().sum(),
                'data_types': data.dtypes.to_dict(),
                'numeric_columns': data.select_dtypes(include=[np.number]).columns.tolist(),
                'categorical_columns': data.select_dtypes(include=['object']).columns.tolist(),
                'timestamp': datetime.now().isoformat()
            }
            
            self.audit_logger.log_event("DATA_QUALITY_VALIDATION", "Data quality validation completed")
            return quality_report
            
        except Exception as e:
            self.audit_logger.log_event("DATA_QUALITY_VALIDATION_ERROR", f"Data quality validation failed: {str(e)}")
            return {}
            
    def suggest_feature_engineering(self, data: pd.DataFrame) -> List[str]:
        """
        Suggest feature engineering operations based on data analysis.
        
        Args:
            data: DataFrame to analyze
            
        Returns:
            List of suggested feature engineering operations
        """
        suggestions = []
        
        try:
            # Analyze numeric columns
            numeric_cols = data.select_dtypes(include=[np.number]).columns
            for col in numeric_cols:
                if data[col].std() > 0:
                    suggestions.append(f"Standardize {col} (z-score normalization)")
                    suggestions.append(f"Normalize {col} (min-max scaling)")
                    
            # Analyze categorical columns
            categorical_cols = data.select_dtypes(include=['object']).columns
            for col in categorical_cols:
                unique_count = data[col].nunique()
                if unique_count <= 10:
                    suggestions.append(f"One-hot encode {col}")
                elif unique_count <= 50:
                    suggestions.append(f"Label encode {col}")
                else:
                    suggestions.append(f"Hash encode {col} or use embedding")
                    
            # Time-based features
            date_cols = data.select_dtypes(include=['datetime64']).columns
            for col in date_cols:
                suggestions.append(f"Extract year, month, day from {col}")
                suggestions.append(f"Extract day of week from {col}")
                suggestions.append(f"Extract hour from {col}")
                
            self.audit_logger.log_event("FEATURE_ENGINEERING_SUGGESTIONS", f"Generated {len(suggestions)} feature engineering suggestions")
            
        except Exception as e:
            self.audit_logger.log_event("FEATURE_ENGINEERING_SUGGESTIONS_ERROR", f"Failed to generate suggestions: {str(e)}")
            
        return suggestions
        
    def get_data_source_info(self, source_type: str) -> Dict[str, Any]:
        """
        Get information about a specific data source type.
        
        Args:
            source_type: Type of data source
            
        Returns:
            Dictionary containing data source information
        """
        source_info = {
            'database': {
                'description': 'Relational or NoSQL databases',
                'advantages': ['Structured data', 'ACID compliance', 'Real-time access'],
                'disadvantages': ['Setup complexity', 'Performance overhead'],
                'best_for': ['Structured data', 'Frequent queries', 'Data consistency']
            },
            'api': {
                'description': 'REST or GraphQL APIs',
                'advantages': ['Real-time data', 'Standardized format', 'Easy integration'],
                'disadvantages': ['Rate limiting', 'API changes', 'Network dependency'],
                'best_for': ['Real-time data', 'External services', 'Microservices']
            },
            'file': {
                'description': 'CSV, Excel, JSON, Parquet files',
                'advantages': ['Simple', 'Portable', 'No network dependency'],
                'disadvantages': ['Static data', 'Manual updates', 'Storage space'],
                'best_for': ['Batch processing', 'Historical data', 'One-time analysis']
            },
            'sensors': {
                'description': 'IoT devices and hardware sensors',
                'advantages': ['Real-time data', 'High frequency', 'Physical world data'],
                'disadvantages': ['Hardware dependency', 'Data noise', 'Calibration needs'],
                'best_for': ['IoT applications', 'Real-time monitoring', 'Physical measurements']
            }
        }
        
        return source_info.get(source_type, {})
        
    def create_data_collection_wizard(self) -> Dict[str, Any]:
        """
        Create a data collection wizard for guided data input.
        
        Returns:
            Dictionary containing collected data configuration
        """
        # This would create a step-by-step wizard for data collection
        # For now, return a template
        wizard_config = {
            'steps': [
                'Select data source type',
                'Configure connection parameters',
                'Select data tables/files',
                'Preview data structure',
                'Configure data filters',
                'Set update frequency',
                'Test connection',
                'Save configuration'
            ],
            'current_step': 0,
            'completed_steps': [],
            'configuration': {}
        }
        
        return wizard_config
