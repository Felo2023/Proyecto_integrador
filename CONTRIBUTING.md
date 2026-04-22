# Contributing Guide

## Getting Started

1. Fork the repository
2. Clone your fork: `git clone https://github.com/YOUR_USERNAME/Proyecto_integrador.git`
3. Create a feature branch: `git checkout -b feature/your-feature`
4. Set up development environment: `./scripts/setup.sh`

## Development Workflow

### 1. Make Changes
- Follow the project structure
- Write tests for new features
- Update documentation

### 2. Run Tests
```bash
./scripts/test.sh
```

### 3. Commit Changes
```bash
# Pre-commit hooks will run automatically
git add .
git commit -m "feat: add new feature"
```

### 4. Push to Your Fork
```bash
git push origin feature/your-feature
```

### 5. Create Pull Request
- Describe the changes clearly
- Reference any related issues
- Ensure CI/CD passes

## Code Style

### Python
- Follow PEP 8
- Use type hints
- Max line length: 100 characters

```python
def process_documents(
    documents: List[str],
    chunk_size: int = 512,
) -> List[Dict[str, Any]]:
    """Process documents with chunking."""
    pass
```

### Naming Conventions
- Functions: `snake_case`
- Classes: `PascalCase`
- Constants: `UPPER_SNAKE_CASE`
- Private: prefix with `_`

## Testing

### Unit Tests
```bash
pytest tests/unit -v
```

### Integration Tests
```bash
pytest tests/integration -v
```

### Coverage Report
```bash
pytest --cov=src --cov-report=html
```

## Documentation

- Update README.md for user-facing changes
- Add docstrings to all functions
- Update API docs in `docs/API.md`
- Keep ARCHITECTURE.md current

## Commit Message Format

```
<type>: <subject>

<body>

<footer>
```

Types:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation
- `style`: Code style changes
- `refactor`: Code refactoring
- `test`: Tests
- `chore`: Maintenance

Examples:
```
feat: add document upload endpoint
fix: resolve vector search timeout
docs: update deployment guide
test: add unit tests for RAG retriever
```

## PR Review Process

1. Code review (2 approvals required)
2. CI/CD tests pass
3. No merge conflicts
4. Deployment approval for production changes

## Questions?

- Check existing issues
- Create a new discussion
- Join our Discord (if available)

Thank you for contributing!
