# Document Skills MCP Server

[![Python 3.12+](https://img.shields.io/badge/python-3.12+-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)
[![Security](https://img.shields.io/badge/security-hardened-green.svg)](SECURITY.md)

A security-hardened Model Context Protocol (MCP) server providing document manipulation tools for PDF, Excel, Word, and PowerPoint files.

## Features

### PDF Tools
- **Extract Text**: Extract text content with optional layout preservation
- **Extract Tables**: Extract structured table data
- **Merge PDFs**: Combine multiple PDF files
- **Split PDFs**: Split into pages or page ranges
- **Metadata**: Extract PDF metadata

### Excel (XLSX) Tools
- **Read Excel**: Read sheets as JSON
- **Analyze**: Get statistics and structure info
- **Write Excel**: Create Excel files from JSON data
- **Convert to CSV**: Export sheets to CSV files

### Word (DOCX) Tools
- **Extract Text**: Extract text and tables
- **Convert to Markdown**: Using pandoc with track changes support
- **Metadata**: Extract document properties
- **Unpack/Pack**: Work with raw OOXML

### PowerPoint (PPTX) Tools
- **Extract Text**: Extract slide content
- **Convert to Markdown**: Using markitdown
- **Generate Thumbnails**: Create slide preview grids
- **Text Inventory**: Get detailed text shape inventory
- **Replace Text**: Batch text replacement with formatting
- **Metadata**: Extract presentation properties
- **Unpack/Pack**: Work with raw OOXML

## Security Features

🔒 **Production-Ready Security Hardening**

- ✅ Path traversal protection
- ✅ Command injection prevention
- ✅ ZIP slip vulnerability protection
- ✅ Input validation and sanitization
- ✅ Subprocess timeout enforcement
- ✅ Error message sanitization
- ✅ XML External Entity (XXE) protection

See [SECURITY.md](SECURITY.md) and [README_SECURITY.md](README_SECURITY.md) for details.

## Installation

### 1. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 2. Install External Tools

**Ubuntu/Debian:**
```bash
sudo apt-get install pandoc poppler-utils
```

**macOS:**
```bash
brew install pandoc poppler
```

**Fedora/RHEL:**
```bash
sudo dnf install pandoc poppler-utils
```

### 3. Configure Allowed Directories

```bash
# Set allowed directories for file access
export DOCUMENT_SKILLS_ALLOWED_DIRS="/var/app/uploads:/var/app/temp"

# Create directories
sudo mkdir -p /var/app/uploads /var/app/temp
sudo chown $USER:$USER /var/app/uploads /var/app/temp
chmod 700 /var/app/uploads /var/app/temp
```

## Usage

### Start the Server

```bash
python mcp_server.py [PORT]
```

Default port: 8421

### Endpoints

- **MCP**: `http://localhost:8421/mcp/messages`
- **Health**: `http://localhost:8421/health`
- **Info**: `http://localhost:8421/`

### Environment Variables

- `DOCUMENT_SKILLS_ALLOWED_DIRS` - Colon-separated list of allowed directories
- `DEBUG_MODE` - Enable detailed error messages (default: false, **never use in production**)

### Example Usage

Connect via MCP client or use HTTP:

```bash
# Health check
curl http://localhost:8421/health

# List available tools
curl http://localhost:8421/
```

## Development

### Code Quality

Run linting:
```bash
pip install ruff
ruff check .
ruff format .
```

### Testing

```bash
# Test path validation
python -c "from security import validate_path; print(validate_path('/tmp/test.pdf'))"

# Test with invalid path (should fail)
python -c "from security import validate_path; validate_path('/etc/passwd')"
```

## Project Structure

```
document_skills_mcp/
├── mcp_server.py           # Main MCP server
├── security.py             # Security validation module
├── requirements.txt        # Python dependencies
├── README.md              # This file
├── README_SECURITY.md     # Security documentation
├── SECURITY.md            # Security policy
├── CONTRIBUTING.md        # Contribution guidelines
├── CHANGELOG.md           # Version history
├── .ruff.toml            # Linting configuration
├── .editorconfig         # Editor configuration
├── .gitignore            # Git ignore patterns
├── docx/                 # DOCX tools and scripts
├── pdf/                  # PDF tools and scripts
├── pptx/                 # PPTX tools and scripts
└── xlsx/                 # XLSX tools and scripts
```

## Contributing

We welcome contributions! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

- Report bugs via [GitHub Issues](https://github.com/youruser/document_skills_mcp/issues)
- Suggest features via [Discussions](https://github.com/youruser/document_skills_mcp/discussions)
- Submit pull requests following our [contribution guide](CONTRIBUTING.md)

## Security

To report security vulnerabilities, please email **security@example.com**.

Do NOT create public GitHub issues for security vulnerabilities.

See [SECURITY.md](SECURITY.md) for our security policy.

## License

This project is licensed under the Apache License 2.0 - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

Based on [Composio's awesome-claude-skills](https://github.com/composiodev/composio/tree/master/awesome-claude-skills) document-skills.

Security practices inspired by:
- [A2A Protocol](https://github.com/a2aproject/A2A)
- [OWASP Secure Coding Practices](https://owasp.org/www-project-secure-coding-practices-quick-reference-guide/)
- [Google Python Style Guide](https://google.github.io/styleguide/pyguide.html)

## Changelog

See [CHANGELOG.md](CHANGELOG.md) for version history and release notes.
