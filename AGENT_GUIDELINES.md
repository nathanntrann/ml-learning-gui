# Agent Guidelines for ML Workflow Manager

This document provides comprehensive guidelines for AI agents working on the ML Workflow Manager project. It covers architecture principles, coding standards, and best practices to ensure consistency and quality across all development work.

## 🏗️ Architecture Principles

### Three-Domain Architecture

The ML Workflow Manager follows a strict **three-domain architecture** that must be maintained at all times:

#### 1. Input Domain (`src/input/`)
- **Purpose**: Handle all user interactions and data collection
- **Responsibilities**:
  - User input validation
  - Data source management
  - Input sanitization
  - User interface components
- **Key Classes**: `InputManager`
- **No Direct Access To**: Processing or output domains

#### 2. Processing Domain (`src/processing/`)
- **Purpose**: Execute ML workflows and manage business logic
- **Responsibilities**:
  - Workflow execution
  - Data processing
  - Algorithm management
  - State management
- **Key Classes**: `WorkflowEngine`
- **No Direct Access To**: Input or output domains

#### 3. Output Domain (`src/output/`)
- **Purpose**: Display results and manage user interface output
- **Responsibilities**:
  - Progress visualization
  - Results display
  - Charts and graphs
  - Status updates
- **Key Classes**: `DisplayManager`
- **No Direct Access To**: Input or processing domains

### Domain Communication Rules

- **Input → Processing**: Input domain can only send validated data to processing domain
- **Processing → Output**: Processing domain can only send results to output domain
- **No Cross-Domain Calls**: Direct method calls between input and output domains are forbidden
- **Data Flow**: Must follow the established pattern: Input → Processing → Output

## 📋 Coding Standards

### Python Standards

#### Code Style
- **PEP 8 Compliance**: Follow Python PEP 8 style guide strictly
- **Line Length**: Maximum 88 characters (Black formatter standard)
- **Indentation**: 4 spaces, no tabs
- **Naming**: Use descriptive names, follow snake_case for variables/functions

#### Type Hints
```python
# REQUIRED: All public functions must have type hints
def process_data(data: pd.DataFrame, config: Dict[str, Any]) -> Tuple[bool, List[str]]:
    """
    Process data according to configuration.
    
    Args:
        data: Input data to process
        config: Processing configuration
        
    Returns:
        Tuple of (success_status, error_messages)
    """
    pass
```

#### Documentation
```python
class DataProcessor:
    """
    Processes data according to specified configuration.
    
    This class handles data transformation, validation, and quality checks.
    It follows the processing domain architecture and maintains data integrity.
    
    Attributes:
        config: Processing configuration dictionary
        validator: Data validation instance
        logger: Audit logging instance
        
    Example:
        processor = DataProcessor(config)
        success, errors = processor.process(dataframe)
    """
    
    def __init__(self, config: Dict[str, Any], audit_logger):
        """
        Initialize the DataProcessor.
        
        Args:
            config: Processing configuration
            audit_logger: Audit logging instance for compliance
        """
        pass
```

### Error Handling

#### Exception Management
```python
def safe_operation(self, data: Any) -> Tuple[bool, Optional[str]]:
    """
    Perform operation with comprehensive error handling.
    
    Returns:
        Tuple of (success, error_message)
    """
    try:
        # Perform operation
        result = self._perform_operation(data)
        return True, None
        
    except ValueError as e:
        error_msg = f"Invalid data format: {str(e)}"
        self.audit_logger.log_error("VALIDATION_ERROR", error_msg)
        return False, error_msg
        
    except Exception as e:
        error_msg = f"Unexpected error: {str(e)}"
        self.audit_logger.log_error("UNEXPECTED_ERROR", error_msg)
        return False, error_msg
```

#### Validation Patterns
```python
def validate_input(self, data: Dict[str, Any]) -> Tuple[bool, List[str]]:
    """
    Validate input data and return validation results.
    
    Returns:
        Tuple of (is_valid, error_messages)
    """
    errors = []
    
    # Required field validation
    required_fields = ['name', 'type', 'config']
    for field in required_fields:
        if field not in data:
            errors.append(f"Missing required field: {field}")
            
    # Data type validation
    if 'config' in data and not isinstance(data['config'], dict):
        errors.append("Config must be a dictionary")
        
    # Business rule validation
    if 'type' in data and data['type'] not in ['workflow', 'model', 'data']:
        errors.append("Type must be one of: workflow, model, data")
        
    return len(errors) == 0, errors
```

## 🔐 Compliance Requirements

### CFR Part 11 Compliance

All code must maintain compliance with CFR Part 11 regulations:

#### Audit Trail Requirements
- **Every Action Logged**: All user actions must be logged with timestamp and user ID
- **Data Integrity**: All data modifications must be tracked
- **User Attribution**: Every operation must be linked to a specific user
- **Session Management**: Maintain session context for all operations

#### Implementation Pattern
```python
def perform_action(self, action: str, target: str, user_id: str, details: Dict[str, Any]):
    """
    Perform action with full audit logging.
    """
    try:
        # Log action start
        self.audit_logger.log_user_action(
            user_id=user_id,
            action=action,
            target=target,
            details=details
        )
        
        # Perform the actual action
        result = self._execute_action(action, target, details)
        
        # Log successful completion
        self.audit_logger.log_event(
            event_type="ACTION_COMPLETED",
            description=f"Action {action} completed successfully",
            details={'result': result, 'user_id': user_id}
        )
        
        return result
        
    except Exception as e:
        # Log failure
        self.audit_logger.log_error(
            error_type="ACTION_FAILED",
            description=f"Action {action} failed: {str(e)}",
            user_id=user_id
        )
        raise
```

### Security Requirements

#### Input Validation
- **Sanitize All Inputs**: Prevent injection attacks
- **Validate File Uploads**: Check file types and sizes
- **Session Security**: Secure session management
- **Access Control**: Role-based permissions

#### Data Protection
- **Encryption**: Sensitive data must be encrypted
- **Access Logging**: All data access must be logged
- **Secure Storage**: Secure storage of credentials and sensitive data

## 🧪 Testing Requirements

### Test Coverage Standards

#### Unit Tests
- **Coverage Target**: Minimum 80% code coverage
- **All Public Methods**: Every public method must have unit tests
- **Edge Cases**: Test boundary conditions and error cases
- **Mocking**: Use mocks for external dependencies

#### Test Structure
```python
class TestDataProcessor:
    """Test suite for DataProcessor class."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.config = {'validation': True, 'max_size': 1000}
        self.audit_logger = MockAuditLogger()
        self.processor = DataProcessor(self.config, self.audit_logger)
        
    def test_valid_data_processing(self):
        """Test successful data processing."""
        data = pd.DataFrame({'col1': [1, 2, 3], 'col2': ['a', 'b', 'c']})
        success, errors = self.processor.process(data)
        
        assert success is True
        assert len(errors) == 0
        
    def test_invalid_data_handling(self):
        """Test handling of invalid data."""
        data = None
        success, errors = self.processor.process(data)
        
        assert success is False
        assert len(errors) > 0
        assert "Data cannot be None" in errors[0]
        
    def test_config_validation(self):
        """Test configuration validation."""
        invalid_config = {'validation': 'invalid'}
        
        with pytest.raises(ValueError, match="Invalid validation config"):
            DataProcessor(invalid_config, self.audit_logger)
```

#### Integration Tests
- **Cross-Domain Testing**: Test interactions between domains
- **Workflow Testing**: Test complete workflow execution
- **Data Flow Testing**: Verify data flows correctly through the system

## 📁 File Organization

### Directory Structure
```
ml-workflow-manager/
├── src/
│   ├── input/           # Input domain
│   ├── processing/      # Processing domain
│   ├── output/          # Output domain
│   └── utils/           # Shared utilities
├── tests/               # Test files
├── docs/                # Documentation
├── config/              # Configuration files
├── logs/                # Log files
└── requirements.txt     # Dependencies
```

### File Naming Conventions
- **Python Files**: snake_case (e.g., `data_processor.py`)
- **Test Files**: `test_` prefix (e.g., `test_data_processor.py`)
- **Configuration Files**: kebab-case (e.g., `ml-workflow-config.json`)
- **Documentation Files**: kebab-case (e.g., `user-guide.md`)

## 🔄 Workflow Patterns

### Standard Workflow Pattern

#### 1. Input Validation
```python
def process_workflow_request(self, request_data: Dict[str, Any], user_id: str):
    """Process workflow request with full validation."""
    # Validate input
    is_valid, errors = self.input_manager.validate_request(request_data)
    if not is_valid:
        return {'success': False, 'errors': errors}
        
    # Log validated request
    self.audit_logger.log_user_action(
        user_id=user_id,
        action="WORKFLOW_REQUEST",
        target="workflow",
        details=request_data
    )
    
    # Process request
    return self.workflow_engine.process_request(request_data, user_id)
```

#### 2. Processing Execution
```python
def execute_workflow(self, workflow_config: Dict[str, Any], user_id: str):
    """Execute workflow with progress tracking."""
    try:
        # Create workflow
        workflow_id = self.workflow_engine.create_workflow(workflow_config)
        
        # Start execution
        success = self.workflow_engine.start_workflow(workflow_id)
        
        if success:
            # Update display
            self.display_manager.update_workflow_status(workflow_id, 'running')
            return {'success': True, 'workflow_id': workflow_id}
        else:
            return {'success': False, 'error': 'Failed to start workflow'}
            
    except Exception as e:
        self.audit_logger.log_error("WORKFLOW_EXECUTION_ERROR", str(e), user_id)
        return {'success': False, 'error': str(e)}
```

#### 3. Output Management
```python
def update_display(self, workflow_id: str, status_data: Dict[str, Any]):
    """Update display with workflow status."""
    try:
        # Update progress display
        self.display_manager.update_progress(workflow_id, status_data)
        
        # Update results if available
        if status_data.get('status') == 'completed':
            results = self.workflow_engine.get_workflow_results(workflow_id)
            self.display_manager.update_results_display(workflow_id, results)
            
    except Exception as e:
        self.audit_logger.log_error("DISPLAY_UPDATE_ERROR", str(e))
```

## 🚫 Anti-Patterns to Avoid

### Architecture Violations
- **Direct Cross-Domain Calls**: Never call methods directly between input and output domains
- **Bypassing Validation**: Never skip input validation steps
- **Hardcoded Values**: Never hardcode configuration values
- **Silent Failures**: Never suppress errors without logging

### Code Quality Issues
- **Long Functions**: Functions should not exceed 50 lines
- **Deep Nesting**: Avoid more than 3 levels of nesting
- **Magic Numbers**: Use named constants instead of magic numbers
- **Unused Imports**: Remove all unused imports

### Security Issues
- **SQL Injection**: Never use string concatenation for SQL queries
- **File Path Traversal**: Always validate file paths
- **Information Disclosure**: Never log sensitive information
- **Weak Authentication**: Implement proper authentication mechanisms

## 📊 Performance Guidelines

### Optimization Principles
- **Lazy Loading**: Load data only when needed
- **Caching**: Cache frequently accessed data
- **Async Operations**: Use async/await for I/O operations
- **Memory Management**: Clean up resources properly

### Monitoring
- **Performance Metrics**: Track execution times and resource usage
- **Memory Usage**: Monitor memory consumption
- **Response Times**: Track UI response times
- **Error Rates**: Monitor error frequencies

## 🔧 Configuration Management

### Configuration Patterns
```python
class ConfigManager:
    """Manages application configuration."""
    
    def __init__(self, config_file: str = "config.json"):
        self.config_file = Path(config_file)
        self.config = self._load_default_config()
        
        if self.config_file.exists():
            self.load_config()
        else:
            self.save_config()
            
    def get_config(self, section: str = None, key: str = None) -> Any:
        """Get configuration value(s)."""
        if section is None:
            return self.config
            
        if section not in self.config:
            return None
            
        if key is None:
            return self.config[section]
            
        return self.config[section].get(key)
        
    def set_config(self, section: str, key: str, value: Any) -> bool:
        """Set configuration value with validation."""
        try:
            # Validate value
            if not self._validate_config_value(section, key, value):
                return False
                
            # Set value
            if section not in self.config:
                self.config[section] = {}
                
            self.config[section][key] = value
            return True
            
        except Exception as e:
            self.audit_logger.log_error("CONFIG_UPDATE_ERROR", str(e))
            return False
```

## 📝 Documentation Requirements

### Code Documentation
- **Class Documentation**: Every class must have comprehensive docstring
- **Method Documentation**: Every public method must have docstring
- **Parameter Documentation**: Document all parameters and return values
- **Example Usage**: Provide usage examples for complex methods

### Architecture Documentation
- **Domain Separation**: Document how domains are separated
- **Data Flow**: Document data flow between components
- **Component Interaction**: Document component relationships
- **Extension Points**: Document how to extend the system

## 🚀 Deployment Guidelines

### Production Readiness
- **Environment Configuration**: Use environment-specific configuration
- **Health Checks**: Implement health check endpoints
- **Monitoring**: Set up comprehensive monitoring
- **Backup Strategy**: Implement automated backup systems

### Security Hardening
- **Authentication**: Enable authentication in production
- **Encryption**: Enable encryption for sensitive data
- **Access Control**: Implement role-based access control
- **Audit Logging**: Ensure audit logging is comprehensive

## 🔍 Code Review Checklist

### Architecture Review
- [ ] Follows three-domain architecture
- [ ] No cross-domain violations
- [ ] Proper separation of concerns
- [ ] Clean interfaces between domains

### Code Quality Review
- [ ] PEP 8 compliance
- [ ] Type hints present
- [ ] Comprehensive documentation
- [ ] Error handling implemented
- [ ] No anti-patterns

### Security Review
- [ ] Input validation implemented
- [ ] No security vulnerabilities
- [ ] Audit logging in place
- [ ] Secure data handling

### Testing Review
- [ ] Unit tests present
- [ ] Test coverage adequate
- [ ] Integration tests included
- [ ] Error cases tested

## 📚 Additional Resources

### Reference Materials
- [Python PEP 8 Style Guide](https://www.python.org/dev/peps/pep-0008/)
- [Python Type Hints](https://docs.python.org/3/library/typing.html)
- [CFR Part 11 Guidelines](https://www.fda.gov/regulatory-information/search-fda-guidance-documents/part-11-electronic-records-electronic-signatures-scope-and-application)
- [Three-Domain Architecture](https://en.wikipedia.org/wiki/Three-tier_architecture)

### Internal Documentation
- [Architecture Overview](docs/architecture.md)
- [API Reference](docs/api-reference.md)
- [User Guide](docs/user-guide.md)
- [Developer Guide](docs/developer-guide.md)

---

**Remember**: These guidelines ensure the ML Workflow Manager maintains high quality, security, and compliance standards. Always follow these principles when contributing to the project.
