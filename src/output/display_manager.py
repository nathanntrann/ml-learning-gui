"""
Display Manager Module
======================

This module handles all results display and progress tracking operations for the ML workflow.
It serves as the interface for presenting workflow results and monitoring progress.

Author: ML Workflow Team
Date: 2024
"""

import tkinter as tk
from tkinter import ttk, messagebox
from typing import Dict, List, Any, Optional
import json
from datetime import datetime
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import pandas as pd
import numpy as np


class DisplayManager:
    """
    Manages all results display and progress tracking operations for the ML workflow.
    
    This class is responsible for:
    - Displaying workflow progress and status
    - Presenting workflow results and metrics
    - Creating visualizations and charts
    - Managing progress bars and status indicators
    - Providing real-time updates and notifications
    """
    
    def __init__(self, root: tk.Tk, audit_logger):
        """
        Initialize the Display Manager.
        
        Args:
            root: The main tkinter root window
            audit_logger: Audit logger instance for tracking operations
        """
        self.root = root
        self.audit_logger = audit_logger
        self.charts = {}
        self.progress_widgets = {}
        
    def create_progress_display(self, parent: tk.Widget, workflow_id: str) -> ttk.Frame:
        """
        Create a progress display widget for a workflow.
        
        Args:
            parent: Parent widget to contain the progress display
            workflow_id: ID of the workflow to display
            
        Returns:
            Frame containing the progress display widgets
        """
        progress_frame = ttk.LabelFrame(parent, text=f"Workflow Progress - {workflow_id}")
        
        # Overall progress
        overall_frame = ttk.Frame(progress_frame)
        overall_frame.pack(fill='x', padx=10, pady=5)
        
        ttk.Label(overall_frame, text="Overall Progress:").pack(side='left')
        overall_progress = ttk.Progressbar(overall_frame, length=300, mode='determinate')
        overall_progress.pack(side='left', padx=10)
        self.progress_widgets[f"{workflow_id}_overall"] = overall_progress
        
        overall_label = ttk.Label(overall_frame, text="0%")
        overall_label.pack(side='left', padx=5)
        self.progress_widgets[f"{workflow_id}_overall_label"] = overall_label
        
        # Current step
        step_frame = ttk.Frame(progress_frame)
        step_frame.pack(fill='x', padx=10, pady=5)
        
        ttk.Label(step_frame, text="Current Step:").pack(side='left')
        current_step_label = ttk.Label(step_frame, text="Not Started", font=('Arial', 10, 'bold'))
        current_step_label.pack(side='left', padx=10)
        self.progress_widgets[f"{workflow_id}_current_step"] = current_step_label
        
        # Status
        status_frame = ttk.Frame(progress_frame)
        status_frame.pack(fill='x', padx=10, pady=5)
        
        ttk.Label(status_frame, text="Status:").pack(side='left')
        status_label = ttk.Label(status_frame, text="Created", font=('Arial', 10))
        status_label.pack(side='left', padx=10)
        self.progress_widgets[f"{workflow_id}_status"] = status_label
        
        return progress_frame
        
    def create_step_progress_display(self, parent: tk.Widget, workflow_id: str, steps: List[Dict[str, Any]]) -> ttk.Frame:
        """
        Create a detailed step-by-step progress display.
        
        Args:
            parent: Parent widget to contain the step progress display
            workflow_id: ID of the workflow
            steps: List of workflow steps
            
        Returns:
            Frame containing the step progress display
        """
        steps_frame = ttk.LabelFrame(parent, text="Step-by-Step Progress")
        
        # Create a treeview for steps
        columns = ("Step", "Status", "Duration", "Output")
        tree = ttk.Treeview(steps_frame, columns=columns, show="headings", height=10)
        
        # Configure columns
        tree.heading("Step", text="Step")
        tree.heading("Status", text="Status")
        tree.heading("Duration", text="Duration (s)")
        tree.heading("Output", text="Output")
        
        tree.column("Step", width=200)
        tree.column("Status", width=100)
        tree.column("Duration", width=100)
        tree.column("Output", width=300)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(steps_frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Store reference to tree
        self.progress_widgets[f"{workflow_id}_steps_tree"] = tree
        
        # Populate steps
        self._populate_steps_tree(tree, steps)
        
        return steps_frame
        
    def _populate_steps_tree(self, tree: ttk.Treeview, steps: List[Dict[str, Any]]):
        """Populate the steps treeview with step information."""
        for step in steps:
            status = getattr(step, 'status', 'pending')
            duration = getattr(step, 'duration', 0)
            output = getattr(step, 'output', {})
            
            # Format output for display
            if output:
                output_str = str(output)[:50] + "..." if len(str(output)) > 50 else str(output)
            else:
                output_str = "No output yet"
                
            tree.insert("", "end", values=(
                getattr(step, 'name', 'Unknown'),
                status.title(),
                f"{duration:.2f}" if duration else "0.00",
                output_str
            ))
            
    def update_progress(self, workflow_id: str, progress_data: Dict[str, Any]):
        """
        Update the progress display for a workflow.
        
        Args:
            workflow_id: ID of the workflow to update
            progress_data: Dictionary containing progress information
        """
        try:
            # Update overall progress
            overall_key = f"{workflow_id}_overall"
            if overall_key in self.progress_widgets:
                progress = progress_data.get('progress', 0)
                self.progress_widgets[overall_key]['value'] = progress
                
                # Update progress label
                label_key = f"{workflow_id}_overall_label"
                if label_key in self.progress_widgets:
                    self.progress_widgets[label_key].config(text=f"{progress:.1f}%")
                    
            # Update current step
            current_step_key = f"{workflow_id}_current_step"
            if current_step_key in self.progress_widgets:
                current_step = progress_data.get('current_step', 0)
                total_steps = progress_data.get('total_steps', 0)
                if total_steps > 0:
                    step_name = self._get_step_name(current_step, progress_data)
                    self.progress_widgets[current_step_key].config(text=f"{step_name} ({current_step + 1}/{total_steps})")
                    
            # Update status
            status_key = f"{workflow_id}_status"
            if status_key in self.progress_widgets:
                status = progress_data.get('status', 'Unknown')
                self.progress_widgets[status_key].config(text=status.title())
                
            # Update steps tree if available
            steps_tree_key = f"{workflow_id}_steps_tree"
            if steps_tree_key in self.progress_widgets:
                self._update_steps_tree(workflow_id, progress_data)
                
        except Exception as e:
            self.audit_logger.log_event("PROGRESS_UPDATE_ERROR", f"Failed to update progress: {str(e)}")
            
    def _get_step_name(self, step_index: int, progress_data: Dict[str, Any]) -> str:
        """Get the name of a step by index."""
        step_names = [
            "Problem Definition", "Data Collection", "Data Cleaning", "Feature Engineering",
            "EDA", "Algorithm Selection", "Model Training", "Model Validation",
            "Fairness Monitoring", "Deployment Planning", "Infrastructure Setup",
            "Model Deployment", "Integration", "Performance Monitoring",
            "Concept Drift Detection", "Model Retraining", "Maintenance"
        ]
        
        if 0 <= step_index < len(step_names):
            return step_names[step_index]
        return "Unknown Step"
        
    def _update_steps_tree(self, workflow_id: str, progress_data: Dict[str, Any]):
        """Update the steps treeview with current progress."""
        # This would update the steps tree with real-time progress
        # For now, it's a placeholder
        pass
        
    def create_results_display(self, parent: tk.Widget, workflow_id: str) -> ttk.Frame:
        """
        Create a results display widget for a workflow.
        
        Args:
            parent: Parent widget to contain the results display
            workflow_id: ID of the workflow to display results for
            
        Returns:
            Frame containing the results display widgets
        """
        results_frame = ttk.LabelFrame(parent, text=f"Workflow Results - {workflow_id}")
        
        # Results summary
        summary_frame = ttk.Frame(results_frame)
        summary_frame.pack(fill='x', padx=10, pady=5)
        
        ttk.Label(summary_frame, text="Execution Summary:", font=('Arial', 12, 'bold')).pack(anchor='w')
        
        # Create labels for summary information
        self.progress_widgets[f"{workflow_id}_total_duration"] = ttk.Label(summary_frame, text="Total Duration: --")
        self.progress_widgets[f"{workflow_id}_total_duration"].pack(anchor='w')
        
        self.progress_widgets[f"{workflow_id}_steps_completed"] = ttk.Label(summary_frame, text="Steps Completed: --")
        self.progress_widgets[f"{workflow_id}_steps_completed"].pack(anchor='w')
        
        self.progress_widgets[f"{workflow_id}_steps_failed"] = ttk.Label(summary_frame, text="Steps Failed: --")
        self.progress_widgets[f"{workflow_id}_steps_failed"].pack(anchor='w')
        
        # Results details
        details_frame = ttk.Frame(results_frame)
        details_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        ttk.Label(details_frame, text="Detailed Results:", font=('Arial', 12, 'bold')).pack(anchor='w')
        
        # Create text widget for detailed results
        results_text = tk.Text(details_frame, height=10, width=80)
        results_text.pack(fill='both', expand=True)
        
        # Add scrollbar
        results_scrollbar = ttk.Scrollbar(details_frame, orient="vertical", command=results_text.yview)
        results_text.configure(yscrollcommand=results_scrollbar.set)
        results_scrollbar.pack(side='right', fill='y')
        
        self.progress_widgets[f"{workflow_id}_results_text"] = results_text
        
        return results_frame
        
    def update_results_display(self, workflow_id: str, results_data: Dict[str, Any]):
        """
        Update the results display for a workflow.
        
        Args:
            workflow_id: ID of the workflow to update results for
            results_data: Dictionary containing results information
        """
        try:
            # Update summary information
            if 'execution_summary' in results_data:
                summary = results_data['execution_summary']
                
                # Update total duration
                duration_key = f"{workflow_id}_total_duration"
                if duration_key in self.progress_widgets:
                    duration = summary.get('total_duration', 0)
                    self.progress_widgets[duration_key].config(text=f"Total Duration: {duration:.2f} seconds")
                    
                # Update steps completed
                completed_key = f"{workflow_id}_steps_completed"
                if completed_key in self.progress_widgets:
                    completed = summary.get('steps_completed', 0)
                    self.progress_widgets[completed_key].config(text=f"Steps Completed: {completed}")
                    
                # Update steps failed
                failed_key = f"{workflow_id}_steps_failed"
                if failed_key in self.progress_widgets:
                    failed = summary.get('steps_failed', 0)
                    self.progress_widgets[failed_key].config(text=f"Steps Failed: {failed}")
                    
            # Update detailed results
            results_text_key = f"{workflow_id}_results_text"
            if results_text_key in self.progress_widgets:
                results_text = self.progress_widgets[results_text_key]
                results_text.delete('1.0', tk.END)
                
                # Format and display results
                if 'steps_output' in results_data:
                    steps_output = results_data['steps_output']
                    for step_id, output in steps_output.items():
                        results_text.insert(tk.END, f"\n{step_id.upper().replace('_', ' ')}:\n")
                        results_text.insert(tk.END, "-" * 50 + "\n")
                        results_text.insert(tk.END, json.dumps(output, indent=2))
                        results_text.insert(tk.END, "\n\n")
                        
        except Exception as e:
            self.audit_logger.log_event("RESULTS_UPDATE_ERROR", f"Failed to update results display: {str(e)}")
            
    def create_metrics_chart(self, parent: tk.Widget, workflow_id: str, metrics_data: Dict[str, Any]) -> ttk.Frame:
        """
        Create a metrics chart widget for displaying workflow metrics.
        
        Args:
            parent: Parent widget to contain the chart
            workflow_id: ID of the workflow
            metrics_data: Dictionary containing metrics data
            
        Returns:
            Frame containing the chart widget
        """
        chart_frame = ttk.LabelFrame(parent, text=f"Metrics Chart - {workflow_id}")
        
        # Create matplotlib figure
        fig, ax = plt.subplots(figsize=(8, 6))
        
        # Example chart - this would be customized based on actual metrics
        if metrics_data:
            # Create sample data for demonstration
            categories = list(metrics_data.keys())
            values = list(metrics_data.values())
            
            # Create bar chart
            bars = ax.bar(categories, values)
            ax.set_title("Workflow Metrics")
            ax.set_xlabel("Metric")
            ax.set_ylabel("Value")
            
            # Rotate x-axis labels for better readability
            plt.setp(ax.get_xticklabels(), rotation=45, ha='right')
            
            # Add value labels on bars
            for bar, value in zip(bars, values):
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height,
                       f'{value:.2f}', ha='center', va='bottom')
        else:
            # Placeholder chart
            ax.text(0.5, 0.5, 'No metrics data available', 
                   ha='center', va='center', transform=ax.transAxes)
            ax.set_title("Workflow Metrics")
            
        # Adjust layout
        plt.tight_layout()
        
        # Create canvas
        canvas = FigureCanvasTkAgg(fig, chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill='both', expand=True)
        
        # Store reference to chart
        self.charts[f"{workflow_id}_metrics"] = fig
        
        return chart_frame
        
    def create_timeline_chart(self, parent: tk.Widget, workflow_id: str, timeline_data: List[Dict[str, Any]]) -> ttk.Frame:
        """
        Create a timeline chart widget for displaying workflow execution timeline.
        
        Args:
            parent: Parent widget to contain the chart
            workflow_id: ID of the workflow
            timeline_data: List of timeline events
            
        Returns:
            Frame containing the timeline chart
        """
        timeline_frame = ttk.LabelFrame(parent, text=f"Execution Timeline - {workflow_id}")
        
        # Create matplotlib figure
        fig, ax = plt.subplots(figsize=(10, 6))
        
        if timeline_data:
            # Extract step names and durations
            step_names = []
            durations = []
            
            for step in timeline_data:
                if hasattr(step, 'name') and hasattr(step, 'duration'):
                    step_names.append(step.name)
                    durations.append(step.duration or 0)
                    
            if step_names and durations:
                # Create horizontal bar chart for timeline
                y_pos = range(len(step_names))
                bars = ax.barh(y_pos, durations)
                
                ax.set_yticks(y_pos)
                ax.set_yticklabels(step_names)
                ax.set_xlabel("Duration (seconds)")
                ax.set_title("Workflow Execution Timeline")
                
                # Add value labels on bars
                for i, (bar, duration) in enumerate(zip(bars, durations)):
                    width = bar.get_width()
                    ax.text(width, bar.get_y() + bar.get_height()/2.,
                           f'{duration:.2f}s', ha='left', va='center')
        else:
            # Placeholder chart
            ax.text(0.5, 0.5, 'No timeline data available', 
                   ha='center', va='center', transform=ax.transAxes)
            ax.set_title("Workflow Execution Timeline")
            
        # Adjust layout
        plt.tight_layout()
        
        # Create canvas
        canvas = FigureCanvasTkAgg(fig, timeline_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill='both', expand=True)
        
        # Store reference to chart
        self.charts[f"{workflow_id}_timeline"] = fig
        
        return timeline_frame
        
    def create_notification_widget(self, parent: tk.Widget) -> ttk.Frame:
        """
        Create a notification widget for displaying workflow events and alerts.
        
        Args:
            parent: Parent widget to contain the notification widget
            
        Returns:
            Frame containing the notification widget
        """
        notification_frame = ttk.LabelFrame(parent, text="Notifications & Alerts")
        
        # Create listbox for notifications
        notification_listbox = tk.Listbox(notification_frame, height=8, width=80)
        notification_listbox.pack(side='left', fill='both', expand=True)
        
        # Add scrollbar
        notification_scrollbar = ttk.Scrollbar(notification_frame, orient="vertical", command=notification_listbox.yview)
        notification_listbox.configure(yscrollcommand=notification_scrollbar.set)
        notification_scrollbar.pack(side='right', fill='y')
        
        # Store reference
        self.progress_widgets['notification_listbox'] = notification_listbox
        
        return notification_frame
        
    def add_notification(self, message: str, level: str = "info"):
        """
        Add a notification message to the notification widget.
        
        Args:
            message: Notification message
            level: Notification level (info, warning, error)
        """
        try:
            if 'notification_listbox' in self.progress_widgets:
                listbox = self.progress_widgets['notification_listbox']
                
                # Format message with timestamp and level
                timestamp = datetime.now().strftime("%H:%M:%S")
                formatted_message = f"[{timestamp}] {level.upper()}: {message}"
                
                # Add to listbox
                listbox.insert(0, formatted_message)
                
                # Limit number of notifications
                if listbox.size() > 100:
                    listbox.delete(100, tk.END)
                    
                # Color code based on level
                if level == "error":
                    listbox.itemconfig(0, {'fg': 'red'})
                elif level == "warning":
                    listbox.itemconfig(0, {'fg': 'orange'})
                else:
                    listbox.itemconfig(0, {'fg': 'black'})
                    
        except Exception as e:
            self.audit_logger.log_event("NOTIFICATION_ERROR", f"Failed to add notification: {str(e)}")
            
    def create_status_summary(self, parent: tk.Widget) -> ttk.Frame:
        """
        Create a status summary widget for displaying overall system status.
        
        Args:
            parent: Parent widget to contain the status summary
            
        Returns:
            Frame containing the status summary widget
        """
        status_frame = ttk.LabelFrame(parent, text="System Status Summary")
        
        # Create grid for status indicators
        status_grid = ttk.Frame(status_frame)
        status_grid.pack(fill='x', padx=10, pady=10)
        
        # System status
        ttk.Label(status_grid, text="System Status:", font=('Arial', 10, 'bold')).grid(row=0, column=0, sticky='w', padx=5, pady=2)
        system_status = ttk.Label(status_grid, text="Online", foreground="green")
        system_status.grid(row=0, column=1, sticky='w', padx=5, pady=2)
        
        # Active workflows
        ttk.Label(status_grid, text="Active Workflows:", font=('Arial', 10, 'bold')).grid(row=1, column=0, sticky='w', padx=5, pady=2)
        active_workflows = ttk.Label(status_grid, text="0")
        active_workflows.grid(row=1, column=1, sticky='w', padx=5, pady=2)
        
        # Completed workflows
        ttk.Label(status_grid, text="Completed Workflows:", font=('Arial', 10, 'bold')).grid(row=2, column=0, sticky='w', padx=5, pady=2)
        completed_workflows = ttk.Label(status_grid, text="0")
        completed_workflows.grid(row=2, column=1, sticky='w', padx=5, pady=2)
        
        # Failed workflows
        ttk.Label(status_grid, text="Failed Workflows:", font=('Arial', 10, 'bold')).grid(row=3, column=0, sticky='w', padx=5, pady=2)
        failed_workflows = ttk.Label(status_grid, text="0")
        failed_workflows.grid(row=3, column=1, sticky='w', padx=5, pady=2)
        
        # Store references
        self.progress_widgets['system_status'] = system_status
        self.progress_widgets['active_workflows'] = active_workflows
        self.progress_widgets['completed_workflows'] = completed_workflows
        self.progress_widgets['failed_workflows'] = failed_workflows
        
        return status_frame
        
    def update_status_summary(self, summary_data: Dict[str, Any]):
        """
        Update the status summary with current system information.
        
        Args:
            summary_data: Dictionary containing status summary information
        """
        try:
            # Update system status
            if 'system_status' in self.progress_widgets:
                status = summary_data.get('system_status', 'Unknown')
                status_widget = self.progress_widgets['system_status']
                status_widget.config(text=status)
                
                # Color code status
                if status == "Online":
                    status_widget.config(foreground="green")
                elif status == "Offline":
                    status_widget.config(foreground="red")
                else:
                    status_widget.config(foreground="orange")
                    
            # Update workflow counts
            if 'active_workflows' in self.progress_widgets:
                active = summary_data.get('active_workflows', 0)
                self.progress_widgets['active_workflows'].config(text=str(active))
                
            if 'completed_workflows' in self.progress_widgets:
                completed = summary_data.get('completed_workflows', 0)
                self.progress_widgets['completed_workflows'].config(text=str(completed))
                
            if 'failed_workflows' in self.progress_widgets:
                failed = summary_data.get('failed_workflows', 0)
                self.progress_widgets['failed_workflows'].config(text=str(failed))
                
        except Exception as e:
            self.audit_logger.log_event("STATUS_UPDATE_ERROR", f"Failed to update status summary: {str(e)}")
            
    def clear_display(self, workflow_id: str):
        """
        Clear all display widgets for a specific workflow.
        
        Args:
            workflow_id: ID of the workflow to clear display for
        """
        try:
            # Clear progress widgets
            keys_to_remove = [key for key in self.progress_widgets.keys() if key.startswith(workflow_id)]
            for key in keys_to_remove:
                del self.progress_widgets[key]
                
            # Clear charts
            chart_keys_to_remove = [key for key in self.charts.keys() if key.startswith(workflow_id)]
            for key in chart_keys_to_remove:
                if key in self.charts:
                    plt.close(self.charts[key])
                    del self.charts[key]
                    
        except Exception as e:
            self.audit_logger.log_event("DISPLAY_CLEAR_ERROR", f"Failed to clear display for workflow {workflow_id}: {str(e)}")
            
    def export_display_data(self, workflow_id: str, export_path: str):
        """
        Export display data for a workflow to a file.
        
        Args:
            workflow_id: ID of the workflow to export
            export_path: Path to export the data to
        """
        try:
            export_data = {
                'workflow_id': workflow_id,
                'export_timestamp': datetime.now().isoformat(),
                'progress_widgets': {},
                'charts': {}
            }
            
            # Export progress widget data
            for key, widget in self.progress_widgets.items():
                if key.startswith(workflow_id):
                    if hasattr(widget, 'cget'):
                        try:
                            export_data['progress_widgets'][key] = widget.cget('text')
                        except:
                            export_data['progress_widgets'][key] = str(widget)
                            
            # Export chart data
            for key, chart in self.charts.items():
                if key.startswith(workflow_id):
                    export_data['charts'][key] = "Chart data exported"
                    
            # Write to file
            with open(export_path, 'w') as f:
                json.dump(export_data, f, indent=2)
                
            self.audit_logger.log_event("DISPLAY_EXPORTED", f"Display data exported for workflow {workflow_id} to {export_path}")
            
        except Exception as e:
            self.audit_logger.log_event("DISPLAY_EXPORT_ERROR", f"Failed to export display data: {str(e)}")
