# Contributing to Document Skills MCP Server

Thank you for your interest in contributing! We welcome contributions from the community.

## How to Contribute

### Reporting Issues

- Search existing issues before creating a new one
- Provide clear description and steps to reproduce
- Include relevant logs, error messages, and system info

### Submitting Changes

1. **Fork the repository** to your GitHub account
2. **Create a feature branch** from `main`:
   ```bash
   git checkout -b feature/your-feature-name
   ```
3. **Make your changes** following our coding standards
4. **Test your changes** thoroughly
5. **Commit with clear messages**:
   ```bash
   git commit -m "feat: add new feature X"
   ```
6. **Push to your fork**:
   ```bash
   git push origin feature/your-feature-name
   ```
7. **Open a Pull Request** to the main repository

### Coding Standards

- Follow PEP 8 Python style guidelines
- Run `ruff check .` before committing (install: `pip install ruff`)
- Run `ruff format .` to auto-format code
- Add type hints to all functions
- Write docstrings for public functions
- Keep functions under 50 lines when possible
- Keep files under 800 lines

### Security

- Never commit credentials, API keys, or secrets
- All file operations must use path validation
- All subprocess calls must use `safe_subprocess_run()`
- Report security issues to: security@example.com (NOT via GitHub issues)

### Testing

Before submitting:
- Test with various file types (PDF, XLSX, DOCX, PPTX)
- Test error handling with invalid inputs
- Test security validations (path traversal, etc.)
- Verify no regression in existing functionality

### Documentation

- Update README.md if adding new features
- Update README_SECURITY.md if changing security behavior
- Add inline comments for complex logic
- Update requirements.txt if adding dependencies

### Commit Message Format

We follow conventional commits:

- `feat:` - New feature
- `fix:` - Bug fix
- `docs:` - Documentation changes
- `style:` - Code style changes (formatting)
- `refactor:` - Code refactoring
- `test:` - Adding tests
- `chore:` - Maintenance tasks

Examples:
```
feat: add support for password-protected PDFs
fix: resolve ZIP slip vulnerability in unpack
docs: update security configuration guide
```

## Code Review Process

1. All submissions require review
2. Maintainers will review within 1 week
3. Address feedback promptly
4. Once approved, maintainer will merge

## Questions?

- Open a [Discussion](https://github.com/youruser/document_skills_mcp/discussions)
- Check existing documentation
- Review closed issues for similar questions

## License

By contributing, you agree that your contributions will be licensed under the same license as the project.
