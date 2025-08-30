# 🤝 Contributing to AI Surveillance System

Thank you for your interest in contributing to the AI Surveillance System! This document provides guidelines and information for contributors.

## 📋 Table of Contents

- [Code of Conduct](#code-of-conduct)
- [How Can I Contribute?](#how-can-i-contribute)
- [Development Setup](#development-setup)
- [Pull Request Process](#pull-request-process)
- [Code Style Guidelines](#code-style-guidelines)
- [Testing Guidelines](#testing-guidelines)
- [Reporting Bugs](#reporting-bugs)
- [Feature Requests](#feature-requests)

## 📜 Code of Conduct

This project and everyone participating in it is governed by our Code of Conduct. By participating, you are expected to uphold this code.

## 🚀 How Can I Contribute?

### Reporting Bugs

- Use the GitHub issue tracker
- Include detailed steps to reproduce the bug
- Provide system information (OS, Python version, etc.)
- Include error messages and stack traces
- Add screenshots if applicable

### Suggesting Enhancements

- Use the GitHub issue tracker with the "enhancement" label
- Describe the feature and its benefits
- Consider implementation complexity
- Provide use cases and examples

### Code Contributions

- Fork the repository
- Create a feature branch
- Make your changes
- Add tests
- Submit a pull request

## 🔧 Development Setup

### Prerequisites

- Python 3.8+
- Git
- pip or conda

### Setup Steps

1. **Fork and Clone**
   ```bash
   git clone https://github.com/yourusername/ai-surveillance-system.git
   cd ai-surveillance-system
   ```

2. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   pip install -r requirements-dev.txt  # If available
   ```

3. **Install Pre-commit Hooks** (Optional)
   ```bash
   pip install pre-commit
   pre-commit install
   ```

4. **Verify Setup**
   ```bash
   python -m pytest tests/ -v
   ```

## 🔄 Pull Request Process

### Before Submitting

1. **Ensure Tests Pass**
   ```bash
   python -m pytest tests/ -v
   python -m pytest tests/ --cov=src --cov-report=html
   ```

2. **Check Code Style**
   ```bash
   # If using black
   black src/ tests/
   
   # If using flake8
   flake8 src/ tests/
   ```

3. **Update Documentation**
   - Update README.md if needed
   - Add docstrings to new functions
   - Update configuration examples

### Pull Request Guidelines

1. **Title**: Clear, descriptive title
2. **Description**: Detailed description of changes
3. **Related Issues**: Link to relevant issues
4. **Screenshots**: If UI changes are involved
5. **Testing**: Describe how you tested the changes

### Example Pull Request

```markdown
## Description
Adds support for multi-camera input sources

## Changes Made
- New MultiCameraInput class in src/utils/
- Updated configuration schema
- Added tests for multi-camera functionality

## Testing
- [x] Unit tests pass
- [x] Integration tests pass
- [x] Manual testing with 2 cameras

## Related Issues
Closes #123

## Screenshots
[Add screenshots if applicable]
```

## 📝 Code Style Guidelines

### Python Code Style

- Follow PEP 8 guidelines
- Use meaningful variable and function names
- Add type hints where appropriate
- Keep functions focused and small
- Add comprehensive docstrings

### Example Code Style

```python
def detect_anomalies(frame: np.ndarray, 
                     config: Dict[str, Any]) -> List[Anomaly]:
    """
    Detect anomalies in the given video frame.
    
    Args:
        frame: Input video frame as numpy array
        config: Configuration dictionary with detection parameters
        
    Returns:
        List of detected anomalies
        
    Raises:
        ValueError: If frame is invalid or config is malformed
    """
    if frame is None or frame.size == 0:
        raise ValueError("Invalid frame provided")
    
    # Process frame and detect anomalies
    anomalies = []
    # ... detection logic ...
    
    return anomalies
```

### File Organization

- Keep related functionality together
- Use descriptive file and directory names
- Separate concerns (detection, anomalies, dashboard, utils)
- Follow the existing project structure

## 🧪 Testing Guidelines

### Test Requirements

- **Coverage**: Aim for 80%+ code coverage
- **Unit Tests**: Test individual functions and classes
- **Integration Tests**: Test component interactions
- **Edge Cases**: Test error conditions and boundary cases

### Test Examples

```python
def test_detection_with_empty_frame():
    """Test detection behavior with empty frame."""
    detector = ObjectDetector()
    empty_frame = np.zeros((480, 640, 3), dtype=np.uint8)
    
    detections, _ = detector.detect(empty_frame)
    
    assert len(detections) == 0
    assert isinstance(detections, list)

def test_detection_with_invalid_input():
    """Test detection behavior with invalid input."""
    detector = ObjectDetector()
    
    with pytest.raises(ValueError):
        detector.detect(None)
```

### Running Tests

```bash
# Run all tests
python -m pytest tests/ -v

# Run specific test file
python -m pytest tests/test_detection.py -v

# Run with coverage
python -m pytest tests/ --cov=src --cov-report=html

# Run specific test function
python -m pytest tests/test_detection.py::test_detection_with_empty_frame -v
```

## 🐛 Reporting Bugs

### Bug Report Template

```markdown
## Bug Description
[Clear description of the bug]

## Steps to Reproduce
1. [Step 1]
2. [Step 2]
3. [Step 3]

## Expected Behavior
[What you expected to happen]

## Actual Behavior
[What actually happened]

## Environment
- OS: [e.g., Windows 10, Ubuntu 20.04]
- Python Version: [e.g., 3.9.7]
- Package Versions: [e.g., torch 1.13.1, opencv 4.7.0]

## Additional Information
[Any other relevant information]
```

## 💡 Feature Requests

### Feature Request Template

```markdown
## Feature Description
[Clear description of the requested feature]

## Use Case
[Why this feature is needed and how it would be used]

## Proposed Implementation
[Optional: How you think this could be implemented]

## Alternatives Considered
[Any alternative solutions you've considered]

## Additional Context
[Any other relevant information]
```

## 📚 Documentation

### Code Documentation

- Add docstrings to all public functions and classes
- Use Google or NumPy docstring format
- Include examples in docstrings for complex functions
- Document parameters, return values, and exceptions

### Project Documentation

- Keep README.md up to date
- Document configuration options
- Provide usage examples
- Include troubleshooting guides

## 🔍 Code Review Process

### Review Checklist

- [ ] Code follows style guidelines
- [ ] Tests are included and pass
- [ ] Documentation is updated
- [ ] No security vulnerabilities
- [ ] Performance considerations addressed
- [ ] Error handling is appropriate

### Review Comments

- Be constructive and helpful
- Suggest specific improvements
- Ask questions when things are unclear
- Praise good work and solutions

## 🎯 Getting Help

- **Issues**: Use GitHub issues for bugs and feature requests
- **Discussions**: Use GitHub Discussions for questions and ideas
- **Wiki**: Check the project wiki for additional documentation
- **Community**: Join our community channels (if available)

## 📈 Recognition

Contributors will be recognized in:
- Project README.md
- Release notes
- Contributor statistics
- Special acknowledgments for significant contributions

---

**Thank you for contributing to the AI Surveillance System! 🎉**

Your contributions help make this project better for everyone in the security and surveillance community.
