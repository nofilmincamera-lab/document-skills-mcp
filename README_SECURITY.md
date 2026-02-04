# Document Skills MCP Server - Security Documentation

## 🔒 Security Features

This MCP server has been hardened with the following security measures:

### 1. Path Traversal Protection
- All file paths are validated before access
- Directory traversal attempts (e.g., `../../etc/passwd`) are blocked
- File access is restricted to configured allowed directories
- Symlinks are resolved and validated

### 2. Command Injection Prevention
- All subprocess calls use secure `subprocess.run()` with `shell=False`
- File paths are validated before being passed to external commands
- Input parameters are sanitized and validated
- Timeouts prevent hung processes

### 3. ZIP Slip Protection
- ZIP extraction validates all member paths
- Prevents path traversal through archive entries
- Uses defusedxml for XML processing (prevents XXE attacks)

### 4. Input Validation
- File extensions are validated
- Page ranges are parsed securely
- Parameter values are validated against whitelists
- Sheet names are sanitized for filesystem safety

### 5. Error Message Sanitization
- Generic error messages in production mode
- Detailed errors only in DEBUG_MODE
- No internal path or stack trace disclosure

## ⚙️ Configuration

### Allowed Directories

By default, the server restricts file access to:
- `/tmp/documents`
- `/var/app/uploads`
- `~/documents`

To configure custom allowed directories, set the environment variable:

```bash
export DOCUMENT_SKILLS_ALLOWED_DIRS="/path/to/dir1:/path/to/dir2:/path/to/dir3"
```

### Debug Mode

For development, enable detailed error messages:

```bash
export DEBUG_MODE=true
```

**⚠️ NEVER enable DEBUG_MODE in production** - it exposes internal error details.

## 🚀 Installation

### 1. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 2. Install External Tools

```bash
# Ubuntu/Debian
sudo apt-get install pandoc poppler-utils

# macOS
brew install pandoc poppler

# Fedora/RHEL
sudo dnf install pandoc poppler-utils
```

### 3. Configure Allowed Directories

```bash
# Create and set permissions for document directories
sudo mkdir -p /var/app/uploads
sudo chown $USER:$USER /var/app/uploads
chmod 700 /var/app/uploads

mkdir -p ~/documents
chmod 700 ~/documents
```

## 🏃 Running the Server

### Basic Usage

```bash
python mcp_server.py [PORT]
```

Default port is 8421.

### Production Deployment

```bash
# Set allowed directories
export DOCUMENT_SKILLS_ALLOWED_DIRS="/var/app/uploads:/var/app/temp"

# Disable debug mode (default)
export DEBUG_MODE=false

# Run server
python mcp_server.py 8421
```

### With systemd (Recommended for Production)

Create `/etc/systemd/system/document-skills-mcp.service`:

```ini
[Unit]
Description=Document Skills MCP Server
After=network.target

[Service]
Type=simple
User=docserver
Group=docserver
WorkingDirectory=/opt/document-skills-mcp
Environment="DOCUMENT_SKILLS_ALLOWED_DIRS=/var/app/uploads:/var/app/temp"
Environment="DEBUG_MODE=false"
ExecStart=/usr/bin/python3 /opt/document-skills-mcp/mcp_server.py 8421
Restart=on-failure
RestartSec=5s

[Install]
WantedBy=multi-user.target
```

Enable and start:

```bash
sudo systemctl enable document-skills-mcp
sudo systemctl start document-skills-mcp
```

## 🔍 Security Checklist

Before deploying to production:

- [ ] Configure allowed directories (avoid `/`, `/home`, `/etc`)
- [ ] Disable DEBUG_MODE
- [ ] Run as non-root user
- [ ] Set restrictive file permissions (700 for directories, 600 for files)
- [ ] Install all system dependencies
- [ ] Keep dependencies updated (`pip install -U -r requirements.txt`)
- [ ] Monitor logs for suspicious activity
- [ ] Implement network firewall rules
- [ ] Enable HTTPS if exposing externally
- [ ] Add authentication layer (not included - add via reverse proxy)

## 🛡️ Threat Model

### Protected Against

✅ Path traversal attacks
✅ Command injection
✅ ZIP slip vulnerabilities
✅ XML External Entity (XXE) attacks
✅ Denial of service (via timeouts)
✅ Information disclosure (via error sanitization)

### Not Protected Against

❌ **Authentication** - No built-in auth (use reverse proxy with auth)
❌ **Rate limiting** - No request throttling (use nginx/HAProxy)
❌ **File size limits** - No upload size restrictions (configure at proxy level)
❌ **Network security** - Use firewall rules and VPN/VPC

## 📊 Monitoring

Monitor these security events:

```bash
# Check for suspicious file access attempts
journalctl -u document-skills-mcp | grep "Security error"

# Monitor for command timeouts
journalctl -u document-skills-mcp | grep "timeout"

# Watch for excessive errors
journalctl -u document-skills-mcp | grep "Error:"
```

## 🐛 Reporting Security Issues

If you discover a security vulnerability, please email:
security@example.com

Do NOT create public GitHub issues for security vulnerabilities.

## 📜 License

See LICENSE file for details.

## 🔄 Updates

Keep the server updated with:

```bash
git pull
pip install -U -r requirements.txt
sudo systemctl restart document-skills-mcp
```

Check for security updates regularly.
