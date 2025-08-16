"""
Audit Logger Module
==================

This module handles audit logging for the ML workflow system, providing
comprehensive tracking of all operations for compliance and debugging purposes.

Author: ML Workflow Team
Date: 2024
"""

import json
import os
from datetime import datetime
from typing import Dict, Any, Optional, List
from pathlib import Path
import logging
import threading
from dataclasses import dataclass, asdict


@dataclass
class AuditEvent:
    """Represents an audit event with all necessary information."""
    timestamp: str
    event_type: str
    event_id: str
    user_id: str
    session_id: str
    description: str
    details: Dict[str, Any]
    severity: str  # 'info', 'warning', 'error', 'critical'
    source: str
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return asdict(self)


class AuditLogger:
    """
    Comprehensive audit logging system for the ML workflow application.
    
    This class is responsible for:
    - Logging all system operations and user actions
    - Maintaining audit trails for compliance (CFR Part 11)
    - Providing search and filtering capabilities
    - Ensuring log integrity and security
    - Managing log rotation and retention
    """
    
    def __init__(self, log_file: str = "audit.log", max_file_size: int = 10 * 1024 * 1024):
        """
        Initialize the Audit Logger.
        
        Args:
            log_file: Path to the audit log file
            max_file_size: Maximum size of log file before rotation (in bytes)
        """
        self.log_file = Path(log_file)
        self.max_file_size = max_file_size
        self.event_counter = 0
        self.lock = threading.Lock()
        
        # Ensure log directory exists
        self.log_file.parent.mkdir(parents=True, exist_ok=True)
        
        # Initialize logging
        self._setup_logging()
        
        # Log system startup
        self.log_event("SYSTEM_STARTUP", "Audit logging system initialized")
        
    def _setup_logging(self):
        """Setup the logging configuration."""
        # Create formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        
        # Create file handler
        file_handler = logging.FileHandler(self.log_file)
        file_handler.setLevel(logging.INFO)
        file_handler.setFormatter(formatter)
        
        # Create logger
        self.logger = logging.getLogger('audit_logger')
        self.logger.setLevel(logging.INFO)
        self.logger.addHandler(file_handler)
        
        # Prevent propagation to root logger
        self.logger.propagate = False
        
    def log_event(self, event_type: str, description: str, details: Dict[str, Any] = None, 
                  severity: str = "info", user_id: str = "system", session_id: str = "system",
                  source: str = "application", ip_address: str = None, user_agent: str = None) -> str:
        """
        Log an audit event.
        
        Args:
            event_type: Type of event (e.g., 'USER_LOGIN', 'WORKFLOW_STARTED')
            description: Human-readable description of the event
            details: Additional details about the event
            severity: Event severity level
            user_id: ID of the user who triggered the event
            session_id: Session ID for the event
            source: Source of the event (e.g., 'application', 'api', 'ui')
            ip_address: IP address of the user (if applicable)
            user_agent: User agent string (if applicable)
            
        Returns:
            Event ID for the logged event
        """
        try:
            with self.lock:
                self.event_counter += 1
                event_id = f"event_{int(datetime.now().timestamp())}_{self.event_counter}"
                
                # Create audit event
                event = AuditEvent(
                    timestamp=datetime.now().isoformat(),
                    event_type=event_type,
                    event_id=event_id,
                    user_id=user_id,
                    session_id=session_id,
                    description=description,
                    details=details or {},
                    severity=severity,
                    source=source,
                    ip_address=ip_address,
                    user_agent=user_agent
                )
                
                # Log to file
                self._write_event_to_file(event)
                
                # Log to logger
                log_message = f"{event_type}: {description}"
                if severity == "error":
                    self.logger.error(log_message)
                elif severity == "warning":
                    self.logger.warning(log_message)
                elif severity == "critical":
                    self.logger.critical(log_message)
                else:
                    self.logger.info(log_message)
                    
                # Check file size and rotate if necessary
                self._check_and_rotate_log()
                
                return event_id
                
        except Exception as e:
            # Fallback logging if audit logging fails
            print(f"Audit logging failed: {str(e)}")
            return "failed"
            
    def _write_event_to_file(self, event: AuditEvent):
        """Write an audit event to the log file."""
        try:
            with open(self.log_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps(event.to_dict()) + '\n')
                
        except Exception as e:
            print(f"Failed to write audit event to file: {str(e)}")
            
    def _check_and_rotate_log(self):
        """Check log file size and rotate if necessary."""
        try:
            if self.log_file.exists() and self.log_file.stat().st_size > self.max_file_size:
                # Create backup file
                backup_file = self.log_file.with_suffix(f'.{datetime.now().strftime("%Y%m%d_%H%M%S")}.bak')
                self.log_file.rename(backup_file)
                
                # Log rotation event
                self.log_event("LOG_ROTATION", f"Audit log rotated to {backup_file.name}")
                
        except Exception as e:
            print(f"Log rotation failed: {str(e)}")
            
    def log_user_action(self, user_id: str, action: str, target: str, details: Dict[str, Any] = None,
                        session_id: str = "unknown", ip_address: str = None, user_agent: str = None):
        """
        Log a user action for audit purposes.
        
        Args:
            user_id: ID of the user performing the action
            action: Action being performed (e.g., 'CREATE', 'UPDATE', 'DELETE')
            target: Target of the action (e.g., 'workflow', 'model', 'data')
            details: Additional details about the action
            session_id: Session ID for the action
            ip_address: IP address of the user
            user_agent: User agent string
        """
        event_type = f"USER_{action.upper()}"
        description = f"User {user_id} performed {action} on {target}"
        
        action_details = {
            'action': action,
            'target': target,
            'user_id': user_id,
            'session_id': session_id
        }
        
        if details:
            action_details.update(details)
            
        self.log_event(
            event_type=event_type,
            description=description,
            details=action_details,
            severity="info",
            user_id=user_id,
            session_id=session_id,
            source="ui",
            ip_address=ip_address,
            user_agent=user_agent
        )
        
    def log_workflow_event(self, workflow_id: str, event_type: str, description: str,
                          details: Dict[str, Any] = None, user_id: str = "system"):
        """
        Log a workflow-related event.
        
        Args:
            workflow_id: ID of the workflow
            event_type: Type of workflow event
            description: Description of the event
            details: Additional details about the event
            user_id: ID of the user who triggered the event
        """
        workflow_details = {
            'workflow_id': workflow_id,
            'user_id': user_id
        }
        
        if details:
            workflow_details.update(details)
            
        self.log_event(
            event_type=f"WORKFLOW_{event_type.upper()}",
            description=description,
            details=workflow_details,
            severity="info",
            user_id=user_id,
            source="workflow_engine"
        )
        
    def log_data_access(self, user_id: str, data_type: str, access_type: str, data_id: str = None,
                        details: Dict[str, Any] = None, session_id: str = "unknown"):
        """
        Log data access events for compliance tracking.
        
        Args:
            user_id: ID of the user accessing data
            data_type: Type of data being accessed
            access_type: Type of access (e.g., 'READ', 'WRITE', 'DELETE')
            data_id: ID of the specific data item
            details: Additional details about the access
            session_id: Session ID for the access
        """
        event_type = f"DATA_{access_type.upper()}"
        description = f"User {user_id} performed {access_type} on {data_type}"
        
        access_details = {
            'data_type': data_type,
            'access_type': access_type,
            'user_id': user_id,
            'session_id': session_id
        }
        
        if data_id:
            access_details['data_id'] = data_id
            
        if details:
            access_details.update(details)
            
        self.log_event(
            event_type=event_type,
            description=description,
            details=access_details,
            severity="info",
            user_id=user_id,
            session_id=session_id,
            source="data_access"
        )
        
    def log_security_event(self, event_type: str, description: str, details: Dict[str, Any] = None,
                          severity: str = "warning", user_id: str = "unknown", ip_address: str = None):
        """
        Log security-related events.
        
        Args:
            event_type: Type of security event
            description: Description of the event
            details: Additional details about the event
            severity: Severity level of the security event
            user_id: ID of the user involved (if applicable)
            ip_address: IP address involved in the event
        """
        security_details = {
            'user_id': user_id,
            'ip_address': ip_address
        }
        
        if details:
            security_details.update(details)
            
        self.log_event(
            event_type=f"SECURITY_{event_type.upper()}",
            description=description,
            details=security_details,
            severity=severity,
            user_id=user_id,
            source="security"
        )
        
    def log_error(self, error_type: str, description: str, error_details: Dict[str, Any] = None,
                  user_id: str = "system", severity: str = "error"):
        """
        Log error events for debugging and monitoring.
        
        Args:
            error_type: Type of error
            description: Description of the error
            error_details: Additional error details
            user_id: ID of the user who encountered the error
            severity: Severity level of the error
        """
        error_info = {
            'error_type': error_type,
            'user_id': user_id
        }
        
        if error_details:
            error_info.update(error_details)
            
        self.log_event(
            event_type=f"ERROR_{error_type.upper()}",
            description=description,
            details=error_info,
            severity=severity,
            user_id=user_id,
            source="error_handler"
        )
        
    def search_events(self, filters: Dict[str, Any] = None, limit: int = 100) -> List[Dict[str, Any]]:
        """
        Search audit events based on filters.
        
        Args:
            filters: Dictionary of filters to apply
            limit: Maximum number of events to return
            
        Returns:
            List of matching audit events
        """
        try:
            events = []
            count = 0
            
            with open(self.log_file, 'r', encoding='utf-8') as f:
                for line in f:
                    if count >= limit:
                        break
                        
                    try:
                        event_data = json.loads(line.strip())
                        
                        # Apply filters if specified
                        if filters and not self._event_matches_filters(event_data, filters):
                            continue
                            
                        events.append(event_data)
                        count += 1
                        
                    except json.JSONDecodeError:
                        continue  # Skip malformed lines
                        
            return events
            
        except Exception as e:
            self.log_error("SEARCH_FAILED", f"Failed to search audit events: {str(e)}")
            return []
            
    def _event_matches_filters(self, event_data: Dict[str, Any], filters: Dict[str, Any]) -> bool:
        """Check if an event matches the specified filters."""
        try:
            for key, value in filters.items():
                if key not in event_data:
                    return False
                    
                if isinstance(value, str):
                    if value.lower() not in str(event_data[key]).lower():
                        return False
                else:
                    if event_data[key] != value:
                        return False
                        
            return True
            
        except Exception:
            return False
            
    def get_events_by_user(self, user_id: str, limit: int = 100) -> List[Dict[str, Any]]:
        """
        Get all events for a specific user.
        
        Args:
            user_id: ID of the user
            limit: Maximum number of events to return
            
        Returns:
            List of events for the user
        """
        return self.search_events(filters={'user_id': user_id}, limit=limit)
        
    def get_events_by_type(self, event_type: str, limit: int = 100) -> List[Dict[str, Any]]:
        """
        Get all events of a specific type.
        
        Args:
            event_type: Type of event to search for
            limit: Maximum number of events to return
            
        Returns:
            List of events of the specified type
        """
        return self.search_events(filters={'event_type': event_type}, limit=limit)
        
    def get_events_by_time_range(self, start_time: str, end_time: str, limit: int = 100) -> List[Dict[str, Any]]:
        """
        Get events within a specific time range.
        
        Args:
            start_time: Start time in ISO format
            end_time: End time in ISO format
            limit: Maximum number of events to return
            
        Returns:
            List of events within the time range
        """
        try:
            events = []
            count = 0
            
            with open(self.log_file, 'r', encoding='utf-8') as f:
                for line in f:
                    if count >= limit:
                        break
                        
                    try:
                        event_data = json.loads(line.strip())
                        event_time = event_data.get('timestamp', '')
                        
                        if start_time <= event_time <= end_time:
                            events.append(event_data)
                            count += 1
                            
                    except json.JSONDecodeError:
                        continue
                        
            return events
            
        except Exception as e:
            self.log_error("TIME_RANGE_SEARCH_FAILED", f"Failed to search events by time range: {str(e)}")
            return []
            
    def get_audit_summary(self) -> Dict[str, Any]:
        """
        Get a summary of audit log statistics.
        
        Returns:
            Dictionary containing audit log summary
        """
        try:
            total_events = 0
            event_types = {}
            users = {}
            severity_counts = {}
            
            with open(self.log_file, 'r', encoding='utf-8') as f:
                for line in f:
                    try:
                        event_data = json.loads(line.strip())
                        total_events += 1
                        
                        # Count event types
                        event_type = event_data.get('event_type', 'unknown')
                        event_types[event_type] = event_types.get(event_type, 0) + 1
                        
                        # Count users
                        user_id = event_data.get('user_id', 'unknown')
                        users[user_id] = users.get(user_id, 0) + 1
                        
                        # Count severity levels
                        severity = event_data.get('severity', 'unknown')
                        severity_counts[severity] = severity_counts.get(severity, 0) + 1
                        
                    except json.JSONDecodeError:
                        continue
                        
            return {
                'total_events': total_events,
                'event_types': event_types,
                'users': users,
                'severity_counts': severity_counts,
                'log_file_size': self.log_file.stat().st_size if self.log_file.exists() else 0,
                'last_updated': datetime.now().isoformat()
            }
            
        except Exception as e:
            self.log_error("SUMMARY_GENERATION_FAILED", f"Failed to generate audit summary: {str(e)}")
            return {}
            
    def export_audit_log(self, export_path: str, filters: Dict[str, Any] = None) -> bool:
        """
        Export audit log to a file with optional filtering.
        
        Args:
            export_path: Path to export the audit log to
            filters: Optional filters to apply to the export
            
        Returns:
            True if export successful, False otherwise
        """
        try:
            events = self.search_events(filters=filters, limit=1000000)  # Large limit for export
            
            with open(export_path, 'w', encoding='utf-8') as f:
                json.dump(events, f, indent=2)
                
            self.log_event("AUDIT_LOG_EXPORTED", f"Audit log exported to {export_path}")
            return True
            
        except Exception as e:
            self.log_error("EXPORT_FAILED", f"Failed to export audit log: {str(e)}")
            return False
            
    def clear_old_logs(self, days_to_keep: int = 365) -> bool:
        """
        Clear old audit log entries to manage storage.
        
        Args:
            days_to_keep: Number of days of logs to keep
            
        Returns:
            True if cleanup successful, False otherwise
        """
        try:
            cutoff_time = datetime.now().timestamp() - (days_to_keep * 24 * 3600)
            temp_file = self.log_file.with_suffix('.tmp')
            
            with open(self.log_file, 'r', encoding='utf-8') as infile, \
                 open(temp_file, 'w', encoding='utf-8') as outfile:
                
                for line in infile:
                    try:
                        event_data = json.loads(line.strip())
                        event_time = datetime.fromisoformat(event_data.get('timestamp', '')).timestamp()
                        
                        if event_time >= cutoff_time:
                            outfile.write(line)
                            
                    except (json.JSONDecodeError, ValueError):
                        continue  # Skip malformed lines
                        
            # Replace original file with filtered file
            temp_file.replace(self.log_file)
            
            self.log_event("OLD_LOGS_CLEARED", f"Cleared logs older than {days_to_keep} days")
            return True
            
        except Exception as e:
            self.log_error("LOG_CLEANUP_FAILED", f"Failed to clear old logs: {str(e)}")
            return False
