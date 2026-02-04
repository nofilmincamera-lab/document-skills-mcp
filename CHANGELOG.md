# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Security hardening module with path validation
- Safe subprocess execution wrapper
- Input validation for all user parameters
- ZIP slip vulnerability protection
- Error message sanitization
- Comprehensive security documentation
- Ruff linting configuration
- EditorConfig for consistent formatting
- Contributing guidelines

### Security
- Fixed command injection vulnerabilities in subprocess calls
- Fixed path traversal vulnerabilities in file operations
- Fixed arbitrary file write vulnerabilities
- Fixed ZIP slip vulnerability in unpack operations
- Added timeout protection for all subprocess calls
- Added comprehensive path validation

### Changed
- All file operations now validate paths against whitelist
- All subprocess calls now use safe_subprocess_run()
- Error messages are now sanitized in production mode

## [0.1.0] - 2026-01-26

### Added
- Initial release
- PDF tools: extract text, extract tables, merge, split, metadata
- XLSX tools: read, analyze, write, convert to CSV
- DOCX tools: extract text, convert to markdown, metadata, unpack/pack
- PPTX tools: extract text, convert to markdown, thumbnails, inventory, replace text, metadata, unpack/pack
- MCP server implementation with SSE transport
- HTTP/SSE endpoint at port 8421
- Health check endpoint

[Unreleased]: https://github.com/youruser/document_skills_mcp/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/youruser/document_skills_mcp/releases/tag/v0.1.0
