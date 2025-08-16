#!/usr/bin/env python3
"""
ML Workflow GUI Application
===========================

A comprehensive GUI application that guides users through the complete machine learning workflow:
1. Problem Definition & Planning
2. Data Work
3. Modeling
4. Deployment & Integration
5. Monitoring & Maintenance

This application follows the three-domain architecture:
- Input Domain: User interactions and data input
- Processing Domain: ML workflow logic and data processing
- Output Domain: Results display and progress tracking

Author: ML Workflow Team
Date: 2024
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog, scrolledtext
import json
import os
from datetime import datetime
from typing import Dict, List, Any, Optional
import threading
import time

# Import custom modules
from src.input.input_manager import InputManager
from src.processing.workflow_engine import WorkflowEngine
from src.output.display_manager import DisplayManager
from src.utils.config_manager import ConfigManager
from src.utils.audit_logger import AuditLogger


class MLWorkflowGUI:
    """
    Main GUI application class that orchestrates the three-domain architecture.
    
    This class serves as the main controller, coordinating between:
    - Input Domain: User interface and data collection
    - Processing Domain: ML workflow execution
    - Output Domain: Results display and progress tracking
    """
    
    def __init__(self, root: tk.Tk):
        """
        Initialize the ML Workflow GUI application.
        
        Args:
            root: The main tkinter root window
        """
        self.root = root
        self.root.title("ML Workflow Manager - Complete ML Lifecycle")
        self.root.geometry("1400x900")
        self.root.configure(bg='#f0f0f0')
        
        # Initialize the three domains
        self.config_manager = ConfigManager()
        self.audit_logger = AuditLogger()
        
        # Initialize domain managers
        self.input_manager = InputManager(self.root, self.audit_logger)
        self.workflow_engine = WorkflowEngine(self.audit_logger)
        self.display_manager = DisplayManager(self.root, self.audit_logger)
        
        # Application state
        self.current_workflow = {}
        self.workflow_history = []
        self.is_workflow_running = False
        
        # Setup the GUI
        self._setup_gui()
        self._setup_menu()
        self._setup_status_bar()
        
        # Log application startup
        self.audit_logger.log_event("APPLICATION_STARTUP", "ML Workflow GUI initialized")
        
    def _setup_gui(self):
        """Setup the main GUI layout with notebook tabs for each workflow phase."""
        # Create main notebook for workflow phases
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Create tabs for each workflow phase
        self._create_problem_definition_tab()
        self._create_data_work_tab()
        self._create_modeling_tab()
        self._create_deployment_tab()
        self._create_monitoring_tab()
        self._create_dashboard_tab()
        
        # Bind notebook events
        self.notebook.bind('<<NotebookTabChanged>>', self._on_tab_changed)
        
    def _create_problem_definition_tab(self):
        """Create the Problem Definition & Planning tab."""
        self.problem_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.problem_frame, text="1. Problem Definition")
        
        # Problem description
        ttk.Label(self.problem_frame, text="Problem Definition & Planning", 
                 font=('Arial', 16, 'bold')).pack(pady=20)
        
        # Problem description input
        ttk.Label(self.problem_frame, text="Describe your business/research problem:").pack(pady=5)
        self.problem_text = scrolledtext.ScrolledText(self.problem_frame, height=6, width=80)
        self.problem_text.pack(pady=5)
        
        # Success metrics
        ttk.Label(self.problem_frame, text="Define success metrics:").pack(pady=5)
        self.metrics_frame = ttk.Frame(self.problem_frame)
        self.metrics_frame.pack(pady=5)
        
        self.accuracy_var = tk.BooleanVar()
        self.auc_var = tk.BooleanVar()
        self.profit_var = tk.BooleanVar()
        self.custom_metrics_var = tk.StringVar()
        
        ttk.Checkbutton(self.metrics_frame, text="Accuracy", variable=self.accuracy_var).pack(side='left', padx=5)
        ttk.Checkbutton(self.metrics_frame, text="AUC", variable=self.auc_var).pack(side='left', padx=5)
        ttk.Checkbutton(self.metrics_frame, text="Profit Increase", variable=self.profit_var).pack(side='left', padx=5)
        ttk.Entry(self.metrics_frame, textvariable=self.custom_metrics_var).pack(side='left', padx=5)
        
        # ML suitability assessment
        ttk.Label(self.problem_frame, text="ML Suitability Assessment:", 
                 font=('Arial', 12, 'bold')).pack(pady=10)
        
        self.ml_suitable_var = tk.StringVar(value="unknown")
        ttk.Radiobutton(self.problem_frame, text="ML is suitable", 
                       variable=self.ml_suitable_var, value="suitable").pack()
        ttk.Radiobutton(self.problem_frame, text="ML might be suitable", 
                       variable=self.ml_suitable_var, value="maybe").pack()
        ttk.Radiobutton(self.problem_frame, text="ML is not suitable", 
                       variable=self.ml_suitable_var, value="not_suitable").pack()
        
        # Save button
        ttk.Button(self.problem_frame, text="Save Problem Definition", 
                  command=self._save_problem_definition).pack(pady=20)
        
    def _create_data_work_tab(self):
        """Create the Data Work tab."""
        self.data_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.data_frame, text="2. Data Work")
        
        ttk.Label(self.data_frame, text="Data Collection & Preparation", 
                 font=('Arial', 16, 'bold')).pack(pady=20)
        
        # Data source selection
        ttk.Label(self.data_frame, text="Data Sources:").pack(pady=5)
        self.data_source_frame = ttk.Frame(self.data_frame)
        self.data_source_frame.pack(pady=5)
        
        ttk.Button(self.data_source_frame, text="Database", 
                  command=lambda: self._select_data_source("database")).pack(side='left', padx=5)
        ttk.Button(self.data_source_frame, text="API", 
                  command=lambda: self._select_data_source("api")).pack(side='left', padx=5)
        ttk.Button(self.data_source_frame, text="File Upload", 
                  command=lambda: self._select_data_source("file")).pack(side='left', padx=5)
        ttk.Button(self.data_source_frame, text="Sensors", 
                  command=lambda: self._select_data_source("sensors")).pack(side='left', padx=5)
        
        # Data quality indicators
        ttk.Label(self.data_frame, text="Data Quality Assessment:", 
                 font=('Arial', 12, 'bold')).pack(pady=10)
        
        self.missing_values_var = tk.StringVar(value="unknown")
        self.duplicates_var = tk.StringVar(value="unknown")
        self.errors_var = tk.StringVar(value="unknown")
        
        ttk.Label(self.data_frame, text="Missing Values:").pack()
        ttk.Combobox(self.data_frame, textvariable=self.missing_values_var, 
                     values=["None", "Low (<5%)", "Medium (5-20%)", "High (>20%)"]).pack()
        
        ttk.Label(self.data_frame, text="Duplicates:").pack()
        ttk.Combobox(self.data_frame, textvariable=self.duplicates_var, 
                     values=["None", "Low", "Medium", "High"]).pack()
        
        ttk.Label(self.data_frame, text="Data Errors:").pack()
        ttk.Combobox(self.data_frame, textvariable=self.errors_var, 
                     values=["None", "Low", "Medium", "High"]).pack()
        
        # Feature engineering
        ttk.Label(self.data_frame, text="Feature Engineering:", 
                 font=('Arial', 12, 'bold')).pack(pady=10)
        
        self.feature_engineering_text = scrolledtext.ScrolledText(self.data_frame, height=4, width=80)
        self.feature_engineering_text.pack(pady=5)
        
        # EDA notes
        ttk.Label(self.data_frame, text="Exploratory Data Analysis Notes:").pack(pady=5)
        self.eda_text = scrolledtext.ScrolledText(self.data_frame, height=4, width=80)
        self.eda_text.pack(pady=5)
        
        # Save button
        ttk.Button(self.data_frame, text="Save Data Work", 
                  command=self._save_data_work).pack(pady=20)
        
    def _create_modeling_tab(self):
        """Create the Modeling tab."""
        self.modeling_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.modeling_frame, text="3. Modeling")
        
        ttk.Label(self.modeling_frame, text="Model Development & Training", 
                 font=('Arial', 16, 'bold')).pack(pady=20)
        
        # Algorithm selection
        ttk.Label(self.modeling_frame, text="Algorithm Selection:").pack(pady=5)
        self.algorithm_frame = ttk.Frame(self.modeling_frame)
        self.algorithm_frame.pack(pady=5)
        
        algorithms = ["Linear Regression", "Logistic Regression", "Random Forest", 
                     "SVM", "Neural Networks", "XGBoost", "Custom"]
        
        self.selected_algorithms = []
        for alg in algorithms:
            var = tk.BooleanVar()
            self.selected_algorithms.append((alg, var))
            ttk.Checkbutton(self.algorithm_frame, text=alg, variable=var).pack(anchor='w')
        
        # Model parameters
        ttk.Label(self.modeling_frame, text="Model Parameters:", 
                 font=('Arial', 12, 'bold')).pack(pady=10)
        
        self.parameters_text = scrolledtext.ScrolledText(self.modeling_frame, height=4, width=80)
        self.parameters_text.pack(pady=5)
        
        # Validation strategy
        ttk.Label(self.modeling_frame, text="Validation Strategy:").pack(pady=5)
        self.validation_var = tk.StringVar(value="cross_validation")
        ttk.Radiobutton(self.modeling_frame, text="Cross-Validation", 
                       variable=self.validation_var, value="cross_validation").pack()
        ttk.Radiobutton(self.modeling_frame, text="Train/Test Split", 
                       variable=self.validation_var, value="train_test").pack()
        ttk.Radiobutton(self.modeling_frame, text="Time Series Split", 
                       variable=self.validation_var, value="time_series").pack()
        
        # Fairness monitoring
        ttk.Label(self.modeling_frame, text="Fairness Monitoring:", 
                 font=('Arial', 12, 'bold')).pack(pady=10)
        
        self.fairness_var = tk.BooleanVar()
        ttk.Checkbutton(self.modeling_frame, text="Enable fairness monitoring", 
                       variable=self.fairness_var).pack()
        
        # Save button
        ttk.Button(self.modeling_frame, text="Save Modeling Configuration", 
                  command=self._save_modeling_config).pack(pady=20)
        
    def _create_deployment_tab(self):
        """Create the Deployment & Integration tab."""
        self.deployment_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.deployment_frame, text="4. Deployment")
        
        ttk.Label(self.deployment_frame, text="Model Deployment & Integration", 
                 font=('Arial', 16, 'bold')).pack(pady=20)
        
        # Deployment method
        ttk.Label(self.deployment_frame, text="Deployment Method:").pack(pady=5)
        self.deployment_method_var = tk.StringVar(value="api")
        ttk.Radiobutton(self.deployment_frame, text="REST API", 
                       variable=self.deployment_method_var, value="api").pack()
        ttk.Radiobutton(self.deployment_frame, text="Web Application", 
                       variable=self.deployment_method_var, value="web").pack()
        ttk.Radiobutton(self.deployment_frame, text="Batch Processing", 
                       variable=self.deployment_method_var, value="batch").pack()
        ttk.Radiobutton(self.deployment_frame, text="Real-time Stream", 
                       variable=self.deployment_method_var, value="stream").pack()
        
        # Integration targets
        ttk.Label(self.deployment_frame, text="Integration Targets:", 
                 font=('Arial', 12, 'bold')).pack(pady=10)
        
        self.integration_vars = {}
        integrations = ["Dashboard", "Mobile App", "Web App", "Automation Pipeline", "IoT Device"]
        
        for integration in integrations:
            var = tk.BooleanVar()
            self.integration_vars[integration] = var
            ttk.Checkbutton(self.deployment_frame, text=integration, variable=var).pack(anchor='w')
        
        # Infrastructure requirements
        ttk.Label(self.deployment_frame, text="Infrastructure Requirements:", 
                 font=('Arial', 12, 'bold')).pack(pady=10)
        
        self.infrastructure_text = scrolledtext.ScrolledText(self.deployment_frame, height=4, width=80)
        self.infrastructure_text.pack(pady=5)
        
        # Save button
        ttk.Button(self.deployment_frame, text="Save Deployment Plan", 
                  command=self._save_deployment_plan).pack(pady=20)
        
    def _create_monitoring_tab(self):
        """Create the Monitoring & Maintenance tab."""
        self.monitoring_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.monitoring_frame, text="5. Monitoring")
        
        ttk.Label(self.monitoring_frame, text="Model Monitoring & Maintenance", 
                 font=('Arial', 16, 'bold')).pack(pady=20)
        
        # Performance tracking
        ttk.Label(self.monitoring_frame, text="Performance Tracking:", 
                 font=('Arial', 12, 'bold')).pack(pady=10)
        
        self.performance_vars = {}
        metrics = ["Accuracy", "Latency", "Throughput", "Error Rate", "Business Metrics"]
        
        for metric in metrics:
            var = tk.BooleanVar()
            self.performance_vars[metric] = var
            ttk.Checkbutton(self.monitoring_frame, text=metric, variable=var).pack(anchor='w')
        
        # Concept drift detection
        ttk.Label(self.monitoring_frame, text="Concept Drift Detection:", 
                 font=('Arial', 12, 'bold')).pack(pady=10)
        
        self.concept_drift_var = tk.BooleanVar()
        ttk.Checkbutton(self.monitoring_frame, text="Enable concept drift detection", 
                       variable=self.concept_drift_var).pack()
        
        # Retraining strategy
        ttk.Label(self.monitoring_frame, text="Retraining Strategy:", 
                 font=('Arial', 12, 'bold')).pack(pady=10)
        
        self.retraining_var = tk.StringVar(value="scheduled")
        ttk.Radiobutton(self.monitoring_frame, text="Scheduled (e.g., monthly)", 
                       variable=self.retraining_var, value="scheduled").pack()
        ttk.Radiobutton(self.monitoring_frame, text="Performance-based", 
                       variable=self.retraining_var, value="performance").pack()
        ttk.Radiobutton(self.monitoring_frame, text="Data change-based", 
                       variable=self.retraining_var, value="data_change").pack()
        
        # Maintenance schedule
        ttk.Label(self.monitoring_frame, text="Maintenance Schedule:", 
                 font=('Arial', 12, 'bold')).pack(pady=10)
        
        self.maintenance_text = scrolledtext.ScrolledText(self.monitoring_frame, height=4, width=80)
        self.maintenance_text.pack(pady=5)
        
        # Save button
        ttk.Button(self.monitoring_frame, text="Save Monitoring Configuration", 
                  command=self._save_monitoring_config).pack(pady=20)
        
    def _create_dashboard_tab(self):
        """Create the Dashboard tab for overview and progress tracking."""
        self.dashboard_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.dashboard_frame, text="Dashboard")
        
        ttk.Label(self.dashboard_frame, text="Workflow Overview & Progress", 
                 font=('Arial', 16, 'bold')).pack(pady=20)
        
        # Progress overview
        self.progress_frame = ttk.LabelFrame(self.dashboard_frame, text="Workflow Progress")
        self.progress_frame.pack(fill='x', padx=20, pady=10)
        
        self.progress_bars = {}
        phases = ["Problem Definition", "Data Work", "Modeling", "Deployment", "Monitoring"]
        
        for phase in phases:
            frame = ttk.Frame(self.progress_frame)
            frame.pack(fill='x', padx=10, pady=5)
            
            ttk.Label(frame, text=f"{phase}:", width=20).pack(side='left')
            progress = ttk.Progressbar(frame, length=300, mode='determinate')
            progress.pack(side='left', padx=10)
            self.progress_bars[phase] = progress
            
            status_label = ttk.Label(frame, text="Not Started", width=15)
            status_label.pack(side='left', padx=10)
            setattr(self, f"{phase.lower().replace(' ', '_')}_status", status_label)
        
        # Workflow actions
        action_frame = ttk.LabelFrame(self.dashboard_frame, text="Workflow Actions")
        action_frame.pack(fill='x', padx=20, pady=10)
        
        ttk.Button(action_frame, text="Start New Workflow", 
                  command=self._start_new_workflow).pack(side='left', padx=10, pady=10)
        ttk.Button(action_frame, text="Load Existing Workflow", 
                  command=self._load_workflow).pack(side='left', padx=10, pady=10)
        ttk.Button(action_frame, text="Export Workflow", 
                  command=self._export_workflow).pack(side='left', padx=10, pady=10)
        ttk.Button(action_frame, text="Generate Report", 
                  command=self._generate_report).pack(side='left', padx=10, pady=10)
        
        # Recent workflows
        recent_frame = ttk.LabelFrame(self.dashboard_frame, text="Recent Workflows")
        recent_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        self.recent_workflows_tree = ttk.Treeview(recent_frame, columns=("Date", "Status", "Progress"), show="headings")
        self.recent_workflows_tree.heading("Date", text="Date")
        self.recent_workflows_tree.heading("Status", text="Status")
        self.recent_workflows_tree.heading("Progress", text="Progress")
        self.recent_workflows_tree.pack(fill='both', expand=True, padx=10, pady=10)
        
    def _setup_menu(self):
        """Setup the application menu bar."""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="New Workflow", command=self._start_new_workflow)
        file_menu.add_command(label="Open Workflow", command=self._load_workflow)
        file_menu.add_command(label="Save Workflow", command=self._save_workflow)
        file_menu.add_separator()
        file_menu.add_command(label="Export Report", command=self._generate_report)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self._exit_application)
        
        # Tools menu
        tools_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Tools", menu=tools_menu)
        tools_menu.add_command(label="Data Validation", command=self._run_data_validation)
        tools_menu.add_command(label="Model Performance", command=self._show_model_performance)
        tools_menu.add_command(label="Workflow Analytics", command=self._show_workflow_analytics)
        
        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="User Guide", command=self._show_user_guide)
        help_menu.add_command(label="About", command=self._show_about)
        
    def _setup_status_bar(self):
        """Setup the status bar at the bottom of the application."""
        self.status_bar = ttk.Frame(self.root)
        self.status_bar.pack(side='bottom', fill='x')
        
        self.status_label = ttk.Label(self.status_bar, text="Ready", relief='sunken', anchor='w')
        self.status_label.pack(side='left', fill='x')
        
        self.progress_var = tk.StringVar(value="0%")
        self.progress_label = ttk.Label(self.status_bar, textvariable=self.progress_var, relief='sunken', anchor='e')
        self.progress_label.pack(side='right')
        
    def _on_tab_changed(self, event):
        """Handle tab change events."""
        current_tab = self.notebook.select()
        tab_name = self.notebook.tab(current_tab, "text")
        self.status_label.config(text=f"Current tab: {tab_name}")
        
        # Update progress based on current tab
        self._update_progress()
        
    def _update_progress(self):
        """Update the progress bars based on completion status."""
        # This would be implemented based on actual workflow completion
        pass
        
    def _select_data_source(self, source_type: str):
        """Handle data source selection."""
        messagebox.showinfo("Data Source", f"Selected data source: {source_type}")
        self.audit_logger.log_event("DATA_SOURCE_SELECTED", f"Data source {source_type} selected")
        
    def _save_problem_definition(self):
        """Save the problem definition configuration."""
        try:
            problem_def = {
                'description': self.problem_text.get('1.0', tk.END).strip(),
                'metrics': {
                    'accuracy': self.accuracy_var.get(),
                    'auc': self.auc_var.get(),
                    'profit': self.profit_var.get(),
                    'custom': self.custom_metrics_var.get()
                },
                'ml_suitable': self.ml_suitable_var.get(),
                'timestamp': datetime.now().isoformat()
            }
            
            self.current_workflow['problem_definition'] = problem_def
            self._update_progress_phase("Problem Definition", 100, "Completed")
            
            messagebox.showinfo("Success", "Problem definition saved successfully!")
            self.audit_logger.log_event("PROBLEM_DEFINITION_SAVED", "Problem definition configuration saved")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save problem definition: {str(e)}")
            self.audit_logger.log_event("ERROR", f"Failed to save problem definition: {str(e)}")
            
    def _save_data_work(self):
        """Save the data work configuration."""
        try:
            data_work = {
                'data_sources': self._get_selected_data_sources(),
                'data_quality': {
                    'missing_values': self.missing_values_var.get(),
                    'duplicates': self.duplicates_var.get(),
                    'errors': self.errors_var.get()
                },
                'feature_engineering': self.feature_engineering_text.get('1.0', tk.END).strip(),
                'eda_notes': self.eda_text.get('1.0', tk.END).strip(),
                'timestamp': datetime.now().isoformat()
            }
            
            self.current_workflow['data_work'] = data_work
            self._update_progress_phase("Data Work", 100, "Completed")
            
            messagebox.showinfo("Success", "Data work configuration saved successfully!")
            self.audit_logger.log_event("DATA_WORK_SAVED", "Data work configuration saved")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save data work: {str(e)}")
            self.audit_logger.log_event("ERROR", f"Failed to save data work: {str(e)}")
            
    def _save_modeling_config(self):
        """Save the modeling configuration."""
        try:
            modeling_config = {
                'algorithms': [alg for alg, var in self.selected_algorithms if var.get()],
                'parameters': self.parameters_text.get('1.0', tk.END).strip(),
                'validation': self.validation_var.get(),
                'fairness_monitoring': self.fairness_var.get(),
                'timestamp': datetime.now().isoformat()
            }
            
            self.current_workflow['modeling'] = modeling_config
            self._update_progress_phase("Modeling", 100, "Completed")
            
            messagebox.showinfo("Success", "Modeling configuration saved successfully!")
            self.audit_logger.log_event("MODELING_CONFIG_SAVED", "Modeling configuration saved")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save modeling config: {str(e)}")
            self.audit_logger.log_event("ERROR", f"Failed to save modeling config: {str(e)}")
            
    def _save_deployment_plan(self):
        """Save the deployment plan."""
        try:
            deployment_plan = {
                'method': self.deployment_method_var.get(),
                'integrations': {name: var.get() for name, var in self.integration_vars.items()},
                'infrastructure': self.infrastructure_text.get('1.0', tk.END).strip(),
                'timestamp': datetime.now().isoformat()
            }
            
            self.current_workflow['deployment'] = deployment_plan
            self._update_progress_phase("Deployment", 100, "Completed")
            
            messagebox.showinfo("Success", "Deployment plan saved successfully!")
            self.audit_logger.log_event("DEPLOYMENT_PLAN_SAVED", "Deployment plan saved")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save deployment plan: {str(e)}")
            self.audit_logger.log_event("ERROR", f"Failed to save deployment plan: {str(e)}")
            
    def _save_monitoring_config(self):
        """Save the monitoring configuration."""
        try:
            monitoring_config = {
                'performance_tracking': {name: var.get() for name, var in self.performance_vars.items()},
                'concept_drift': self.concept_drift_var.get(),
                'retraining': self.retraining_var.get(),
                'maintenance_schedule': self.maintenance_text.get('1.0', tk.END).strip(),
                'timestamp': datetime.now().isoformat()
            }
            
            self.current_workflow['monitoring'] = monitoring_config
            self._update_progress_phase("Monitoring", 100, "Completed")
            
            messagebox.showinfo("Success", "Monitoring configuration saved successfully!")
            self.audit_logger.log_event("MONITORING_CONFIG_SAVED", "Monitoring configuration saved")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save monitoring config: {str(e)}")
            self.audit_logger.log_event("ERROR", f"Failed to save monitoring config: {str(e)}")
            
    def _get_selected_data_sources(self):
        """Get the selected data sources."""
        # This would be implemented based on the actual data source selection
        return ["database", "api"]  # Placeholder
        
    def _update_progress_phase(self, phase: str, progress: int, status: str):
        """Update the progress for a specific phase."""
        if phase in self.progress_bars:
            self.progress_bars[phase]['value'] = progress
            
        # Update status label
        status_attr = f"{phase.lower().replace(' ', '_')}_status"
        if hasattr(self, status_attr):
            getattr(self, status_attr).config(text=status)
            
    def _start_new_workflow(self):
        """Start a new workflow."""
        if messagebox.askyesno("New Workflow", "Start a new workflow? This will clear all current data."):
            self.current_workflow = {}
            self._reset_all_progress()
            self.audit_logger.log_event("NEW_WORKFLOW_STARTED", "New workflow started")
            
    def _load_workflow(self):
        """Load an existing workflow from file."""
        filename = filedialog.askopenfilename(
            title="Load Workflow",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if filename:
            try:
                with open(filename, 'r') as f:
                    self.current_workflow = json.load(f)
                self._load_workflow_data()
                messagebox.showinfo("Success", "Workflow loaded successfully!")
                self.audit_logger.log_event("WORKFLOW_LOADED", f"Workflow loaded from {filename}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load workflow: {str(e)}")
                
    def _save_workflow(self):
        """Save the current workflow to file."""
        if not self.current_workflow:
            messagebox.showwarning("Warning", "No workflow data to save!")
            return
            
        filename = filedialog.asksaveasfilename(
            title="Save Workflow",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if filename:
            try:
                with open(filename, 'w') as f:
                    json.dump(self.current_workflow, f, indent=2)
                messagebox.showinfo("Success", "Workflow saved successfully!")
                self.audit_logger.log_event("WORKFLOW_SAVED", f"Workflow saved to {filename}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save workflow: {str(e)}")
                
    def _export_workflow(self):
        """Export the workflow as a report."""
        if not self.current_workflow:
            messagebox.showwarning("Warning", "No workflow data to export!")
            return
            
        filename = filedialog.asksaveasfilename(
            title="Export Workflow Report",
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        
        if filename:
            try:
                self._generate_workflow_report(filename)
                messagebox.showinfo("Success", "Workflow report exported successfully!")
                self.audit_logger.log_event("WORKFLOW_EXPORTED", f"Workflow exported to {filename}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to export workflow: {str(e)}")
                
    def _generate_workflow_report(self, filename: str):
        """Generate a comprehensive workflow report."""
        with open(filename, 'w') as f:
            f.write("ML Workflow Report\n")
            f.write("=" * 50 + "\n\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
            for phase, data in self.current_workflow.items():
                f.write(f"{phase.upper().replace('_', ' ')}\n")
                f.write("-" * 30 + "\n")
                f.write(json.dumps(data, indent=2))
                f.write("\n\n")
                
    def _generate_report(self):
        """Generate a comprehensive report."""
        self._export_workflow()
        
    def _reset_all_progress(self):
        """Reset all progress bars and status labels."""
        for phase in self.progress_bars:
            self.progress_bars[phase]['value'] = 0
            
        # Reset status labels
        for phase in ["Problem Definition", "Data Work", "Modeling", "Deployment", "Monitoring"]:
            status_attr = f"{phase.lower().replace(' ', '_')}_status"
            if hasattr(self, status_attr):
                getattr(self, status_attr).config(text="Not Started")
                
    def _load_workflow_data(self):
        """Load workflow data into the GUI components."""
        # This would populate all the GUI components with loaded data
        pass
        
    def _run_data_validation(self):
        """Run data validation tools."""
        messagebox.showinfo("Data Validation", "Data validation tools would be implemented here.")
        
    def _show_model_performance(self):
        """Show model performance metrics."""
        messagebox.showinfo("Model Performance", "Model performance metrics would be displayed here.")
        
    def _show_workflow_analytics(self):
        """Show workflow analytics."""
        messagebox.showinfo("Workflow Analytics", "Workflow analytics would be displayed here.")
        
    def _show_user_guide(self):
        """Show the user guide."""
        messagebox.showinfo("User Guide", "User guide documentation would be displayed here.")
        
    def _show_about(self):
        """Show about information."""
        messagebox.showinfo("About", 
                          "ML Workflow Manager v1.0\n\n"
                          "A comprehensive GUI application for managing the complete ML lifecycle.\n\n"
                          "Follows three-domain architecture:\n"
                          "- Input Domain: User interface and data collection\n"
                          "- Processing Domain: ML workflow execution\n"
                          "- Output Domain: Results display and progress tracking")
        
    def _exit_application(self):
        """Exit the application."""
        if messagebox.askyesno("Exit", "Are you sure you want to exit?"):
            self.audit_logger.log_event("APPLICATION_EXIT", "Application exiting")
            self.root.quit()


def main():
    """Main entry point for the application."""
    root = tk.Tk()
    app = MLWorkflowGUI(root)
    
    # Set application icon and styling
    try:
        root.iconbitmap('assets/icon.ico')
    except:
        pass  # Icon file not available
        
    # Start the main event loop
    root.mainloop()


if __name__ == "__main__":
    main()
