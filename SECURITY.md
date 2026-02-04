# Security Policy

## Reporting Security Issues

**Please do not report security vulnerabilities through public GitHub issues.**

To report a security issue, please email: **security@example.com**

You should receive a response within 48 hours. If for some reason you do not, please follow up via email to ensure we received your original message.

Please include the following information in your report:

- Type of issue (e.g., command injection, path traversal, etc.)
- Full paths of affected source files
- Location of the affected code (tag/branch/commit or direct URL)
- Step-by-step instructions to reproduce the issue
- Proof-of-concept or exploit code (if possible)
- Impact of the issue and how an attacker might exploit it

## Disclosure Policy

We follow coordinated disclosure:

1. Security report received and acknowledged (within 48 hours)
2. Issue investigated and validated (within 1 week)
3. Fix developed and tested (timeline depends on severity)
4. Security advisory published with fix
5. Public disclosure after fix is deployed

## Security Best Practices for Users

When deploying this server:

1. **Configure allowed directories** - Never allow access to `/`, `/etc`, `/home`
2. **Disable DEBUG_MODE** in production
3. **Run as non-root user** with minimal permissions
4. **Add authentication layer** via reverse proxy (nginx, HAProxy)
5. **Enable HTTPS** if exposed to network
6. **Keep dependencies updated** regularly
7. **Monitor logs** for suspicious activity
8. **Use firewall rules** to restrict access

See [README_SECURITY.md](README_SECURITY.md) for detailed security configuration.

## Supported Versions

| Version | Supported          |
| ------- | ------------------ |
| 0.1.x   | :white_check_mark: |

## Security Measures

This project implements:

- Path traversal protection
- Command injection prevention
- ZIP slip vulnerability protection
- Subprocess timeout enforcement
- Input validation and sanitization
- Error message sanitization
- XML External Entity (XXE) protection (via defusedxml)

See our [Security Documentation](README_SECURITY.md) for complete details.
