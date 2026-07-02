# Contributing to Smart Navigation

Thank you for your interest in contributing to the Smart Navigation project! This document provides guidelines and instructions for contributing.

## Code of Conduct

- Be respectful and inclusive
- Welcome diverse perspectives
- Focus on constructive feedback
- Maintain professional communication

## Getting Started

### 1. Fork and Clone

```bash
# Fork the repository on GitHub
git clone https://github.com/yourusername/smart_navigation.git
cd smart_navigation
```

### 2. Setup Development Environment

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
make install-dev

# Install pre-commit hooks
make pre-commit-install
```

### 3. Create Feature Branch

```bash
git checkout -b feature/your-feature-name
# or
git checkout -b fix/issue-number
```

## Development Workflow

### Writing Code

1. **Follow the Style Guide**
   - Use Black for code formatting
   - Follow PEP 8 standards
   - Type hints recommended
   - Comprehensive docstrings

2. **Code Quality**
   ```bash
   # Format code
   make format
   
   # Run linters
   make lint
   
   # Type checking
   make type-check
   
   # Security scanning
   make security
   
   # All quality checks
   make quality
   ```

3. **Testing**
   ```bash
   # Run tests
   make test
   
   # With coverage
   make test-cov
   
   # Minimum 70% coverage required
   ```

### Commit Guidelines

Use clear, descriptive commit messages:

```bash
# Format: type: brief description

# Examples:
git commit -m "feat: add room search functionality"
git commit -m "fix: correct path calculation algorithm"
git commit -m "docs: update API documentation"
git commit -m "test: add tests for navigation service"
git commit -m "refactor: improve error handling"
git commit -m "perf: optimize database queries"
```

**Types:**
- `feat:` New feature
- `fix:` Bug fix
- `docs:` Documentation
- `test:` Tests
- `refactor:` Code refactoring
- `perf:` Performance improvement
- `style:` Code style
- `chore:` Build, dependencies, tooling

## Pull Request Process

### Before Submitting

1. **Update Branch**
   ```bash
   git fetch origin
   git rebase origin/main
   ```

2. **Run Tests**
   ```bash
   make test-cov  # Must have 70%+ coverage
   make quality   # All checks must pass
   ```

3. **Update Documentation**
   - Update README.md if needed
   - Add docstrings for new functions
   - Update API_DOCUMENTATION.md for API changes
   - Update CHANGELOG.md

### Submitting PR

1. Push to your fork:
   ```bash
   git push origin feature/your-feature-name
   ```

2. Create Pull Request on GitHub with:
   - Clear title describing the change
   - Detailed description of changes
   - Reference to related issues (`Closes #123`)
   - Screenshots for UI changes

3. PR Template:
   ```markdown
   ## Description
   Brief description of changes
   
   ## Type of Change
   - [ ] Bug fix
   - [ ] New feature
   - [ ] Breaking change
   - [ ] Documentation update
   
   ## Changes Made
   - Change 1
   - Change 2
   - Change 3
   
   ## Testing
   - How was this tested?
   - Test coverage information
   
   ## Checklist
   - [ ] Code follows style guide
   - [ ] Tests added/updated
   - [ ] Documentation updated
   - [ ] No breaking changes
   - [ ] All checks passing
   ```

## Issues

### Reporting Bugs

Use the bug report template:

```markdown
## Describe the Bug
Clear description of the issue

## Steps to Reproduce
1. Step one
2. Step two
3. etc.

## Expected Behavior
What should happen

## Actual Behavior
What actually happens

## Environment
- Python version
- Django version
- OS

## Screenshots/Logs
If applicable
```

### Feature Requests

Use the feature request template:

```markdown
## Feature Description
What you want to add

## Use Case
Why do you need this?

## Proposed Solution
How should it work?

## Alternatives
Other solutions considered

## Additional Context
Any other information
```

## Project Structure Overview

```
smart_navigation/
├── navigator/              # Main app
│   ├── models.py          # Database models
│   ├── views.py           # API views
│   ├── serializers.py     # DRF serializers
│   ├── services.py        # Business logic
│   ├── tests/             # Test suite
│   ├── migrations/        # Database migrations
│   └── ...
├── smart_navigation/      # Django project
│   ├── settings.py        # Settings
│   ├── urls.py            # URL routing
│   └── ...
├── templates/             # HTML templates
├── static/                # Static files
├── docs/                  # Documentation
└── README.md
```

## Testing Guidelines

### Writing Tests

```python
# tests/test_models.py
import pytest
from navigator.models import Room, Floor

@pytest.mark.django_db
class TestRoom:
    def test_room_creation(self):
        floor = Floor.objects.create(
            floor_number=1, 
            floor_name='Ground Floor'
        )
        room = Room.objects.create(
            room_name='Room 1',
            floor=floor
        )
        assert room.room_name == 'Room 1'
        assert room.floor.floor_name == 'Ground Floor'

    def test_room_str(self):
        floor = Floor.objects.create(
            floor_number=1,
            floor_name='Ground Floor'
        )
        room = Room.objects.create(
            room_name='Test Room',
            floor=floor
        )
        assert str(room) == 'Test Room'
```

### Test Coverage

- Minimum 70% code coverage required
- Test all critical paths
- Include edge cases and error scenarios
- Use fixtures for test data

## Documentation

### Writing Documentation

- Use Markdown format
- Clear, concise language
- Include examples and code snippets
- Keep documentation up-to-date with code

### Types of Documentation

1. **Code Documentation**
   - Module docstrings
   - Function/method docstrings
   - Inline comments for complex logic

2. **User Documentation**
   - README.md
   - API_DOCUMENTATION.md
   - DEPLOYMENT.md

3. **API Documentation**
   - Endpoint descriptions
   - Request/response examples
   - Error handling
   - Authentication requirements

## Code Review Process

### What Reviewers Look For

- ✅ Code quality and style
- ✅ Test coverage
- ✅ Documentation
- ✅ Performance implications
- ✅ Security considerations
- ✅ Breaking changes
- ✅ Best practices

### Review Feedback

- Be constructive and respectful
- Explain the reasoning
- Suggest improvements
- Acknowledge good work

## Performance Guidelines

- ✅ Optimize database queries
- ✅ Use select_related/prefetch_related
- ✅ Implement caching where appropriate
- ✅ Avoid N+1 queries
- ✅ Profile before optimizing
- ✅ Document performance implications

## Security Guidelines

- ✅ Validate all inputs
- ✅ Use Django ORM (prevents SQL injection)
- ✅ Don't commit secrets
- ✅ Follow security best practices
- ✅ Review security implications
- ✅ Use HTTPS in production
- ✅ Keep dependencies updated

## Release Process

### Versioning

Use Semantic Versioning (MAJOR.MINOR.PATCH):
- MAJOR: Breaking changes
- MINOR: New features (backward compatible)
- PATCH: Bug fixes

### Release Checklist

- [ ] Update version number
- [ ] Update CHANGELOG.md
- [ ] Run all tests
- [ ] Update documentation
- [ ] Create GitHub release with notes
- [ ] Tag commit with version

## Tools & Resources

### Development Tools

```bash
# Code formatting
make format

# Linting
make lint

# Type checking
make type-check

# Security scanning
make security

# Testing
make test
make test-cov

# Run all checks
make quality
```

### Useful Resources

- [Django Documentation](https://docs.djangoproject.com/)
- [Django REST Framework](https://www.django-rest-framework.org/)
- [Python Best Practices](https://pep8.org/)
- [Type Hints](https://docs.python.org/3/library/typing.html)

## Communication

### Getting Help

- Open an issue for bugs
- Start a discussion for questions
- Check existing issues/discussions
- Contact maintainers if needed

### Chat/Community

- GitHub Discussions for general questions
- Issues for bug reports and features
- Pull request comments for code review

## Recognition

Contributors will be:
- Mentioned in CHANGELOG.md
- Added to contributors list (if desired)
- Acknowledged in release notes

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

## Questions?

- Check existing documentation
- Review past pull requests
- Open an issue with your question
- Contact the maintainers

Thank you for contributing to Smart Navigation! 🚀
