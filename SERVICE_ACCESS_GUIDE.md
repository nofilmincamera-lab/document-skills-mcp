# Service Access Guide - Document Skills MCP System
**Last Updated:** 2026-02-06
**Purpose:** Complete reference for all services, databases, and tools with connection details

---

## Overview

This system runs **13 active services** across Docker containers, systemd services, and local processes. All services are accessible from localhost for development and can be configured for remote access.

---

## Database Services

### 1. PostgreSQL (Primary Database)

**Container:** `bpo-postgres`
**Image:** `postgres:16-alpine`
**Status:** ✅ Running

**Connection Details:**
```
Host:     localhost (or 172.28.0.1 from Docker network)
Port:     5432
Database: bpo_enrichment
Username: bpo_user
Password: bpo_secure_password_2025
```

**Connection String:**
```
postgresql://bpo_user:bpo_secure_password_2025@localhost:5432/bpo_enrichment
```

**Python Connection (psycopg2):**
```python
import psycopg2

conn = psycopg2.connect(
    host="localhost",
    port=5432,
    database="bpo_enrichment",
    user="bpo_user",
    password="bpo_secure_password_2025"
)
```

**CLI Access:**
```bash
psql -h localhost -p 5432 -U bpo_user -d bpo_enrichment
# Password: bpo_secure_password_2025
```

**Databases Available:**
- `bpo_enrichment` - Main production database
- `bpo_intelligence` - Analytics/ML database
- `metabase` - Metabase metadata

**Service Accounts:**

**Read-Only User:**
```sql
-- Create read-only user for reporting/analytics
CREATE USER readonly_user WITH PASSWORD 'readonly_pass_2026';
GRANT CONNECT ON DATABASE bpo_enrichment TO readonly_user;
GRANT USAGE ON SCHEMA public TO readonly_user;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO readonly_user;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON TABLES TO readonly_user;
```

**Read-Write User (already exists):**
```
Username: bpo_user
Password: bpo_secure_password_2025
Privileges: Full access to bpo_enrichment
```

**Docker Management:**
```bash
# View logs
docker logs bpo-postgres -f

# Restart
docker restart bpo-postgres

# Backup database
docker exec bpo-postgres pg_dump -U bpo_user bpo_enrichment > backup_$(date +%Y%m%d).sql

# Restore database
cat backup_20260206.sql | docker exec -i bpo-postgres psql -U bpo_user bpo_enrichment
```

---

### 2. Qdrant (Vector Database)

**Container:** `qdrant`
**Image:** `qdrant/qdrant:latest`
**Status:** ✅ Running

**Connection Details:**
```
Host:     localhost
Port:     6333 (HTTP API)
Port:     6334 (gRPC)
Dashboard: http://localhost:6333/dashboard
```

**Python Connection:**
```python
from qdrant_client import QdrantClient

client = QdrantClient(
    host="localhost",
    port=6333,
    timeout=60
)

# Check collections
collections = client.get_collections()
print(collections)
```

**REST API:**
```bash
# List collections
curl http://localhost:6333/collections

# Collection info
curl http://localhost:6333/collections/slides

# Search vectors
curl -X POST http://localhost:6333/collections/slides/points/search \
  -H "Content-Type: application/json" \
  -d '{
    "vector": [0.1, 0.2, 0.3, ...],
    "limit": 10
  }'
```

**Collections:**
- `slides` - Slide embeddings for semantic search
- (Check dashboard for full list: http://localhost:6333/dashboard)

**Service Access:**

**Read-Only:** No built-in auth (use network restrictions)
**Read-Write:** Full API access at port 6333

**Docker Management:**
```bash
# View logs
docker logs qdrant -f

# Restart
docker restart qdrant

# Backup
docker exec qdrant tar czf /qdrant/storage/backup.tar.gz /qdrant/storage
docker cp qdrant:/qdrant/storage/backup.tar.gz ./qdrant_backup_$(date +%Y%m%d).tar.gz
```

---

### 3. Redis (Caching & Queue)

**Container:** `bpo-redis`
**Image:** `redis:7-alpine`
**Status:** ✅ Running

**Connection Details:**
```
Host:     localhost
Port:     6379
Password: (None - open access)
```

**Python Connection:**
```python
import redis

r = redis.Redis(
    host='localhost',
    port=6379,
    decode_responses=True
)

# Test connection
r.ping()  # Returns True

# Set/get key
r.set('test_key', 'test_value')
print(r.get('test_key'))
```

**CLI Access:**
```bash
# Connect to Redis
docker exec -it bpo-redis redis-cli

# Commands
> PING
> KEYS *
> INFO
```

**Docker Management:**
```bash
# View logs
docker logs bpo-redis -f

# Restart
docker restart bpo-redis
```

---

### 4. Redis (Agent Memory)

**Container:** `agent-memory-redis`
**Image:** `redis/redis-stack-server:latest`
**Status:** ✅ Running

**Connection Details:**
```
Host:     localhost
Port:     6380 (mapped from 6379)
Password: (None)
```

**Features:**
- Redis Stack with JSON, Search, TimeSeries modules
- Used for agent state persistence

---

## AI/ML Services

### 5. Ollama (Local LLM Server)

**Service:** `ollama.service` (systemd)
**Status:** ✅ Running

**Connection Details:**
```
Host:     localhost
Port:     11434
API:      http://localhost:11434/api
```

**Loaded Models:**
```
- gpt-oss:120b-analytics
- foundever-voice-q5
- llama3.2:3b
- qwen2.5:7b
- (others - check with API)
```

**API Access:**
```bash
# List models
curl http://localhost:11434/api/tags

# Generate text
curl http://localhost:11434/api/generate -d '{
  "model": "llama3.2:3b",
  "prompt": "What is customer service excellence?",
  "stream": false
}'

# Chat completion
curl http://localhost:11434/api/chat -d '{
  "model": "gpt-oss:120b-analytics",
  "messages": [
    {"role": "user", "content": "Summarize this slide content..."}
  ]
}'
```

**Python Integration:**
```python
import httpx

async def generate_content(prompt: str, model: str = "llama3.2:3b"):
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "http://localhost:11434/api/generate",
            json={
                "model": model,
                "prompt": prompt,
                "stream": False
            },
            timeout=30.0
        )
        return response.json()

# Usage
result = await generate_content("Generate a slide about customer retention")
print(result['response'])
```

**Model Management:**
```bash
# Pull new model
ollama pull llama3.2:3b

# List models
ollama list

# Remove model
ollama rm model_name

# Check service status
systemctl status ollama
```

---

## Web Services

### 6. Metabase (Analytics Dashboard)

**Container:** `bpo-metabase`
**Image:** `metabase/metabase:latest`
**Status:** ✅ Running

**Connection Details:**
```
URL:      http://localhost:3000
Email:    admin@foundever.com (setup required)
Password: (Set during initial setup)
```

**Database Connection (already configured):**
- PostgreSQL: `bpo-postgres:5432/bpo_enrichment`
- User: `bpo_user`

**Service Accounts:**

**Admin Access:**
- Full access to all dashboards, queries, databases
- Can create users and manage permissions

**Viewer Access (create in Metabase UI):**
- Read-only access to dashboards
- Cannot create queries or modify data

**API Access:**
```bash
# Get session token
curl -X POST http://localhost:3000/api/session \
  -H "Content-Type: application/json" \
  -d '{
    "username": "admin@foundever.com",
    "password": "your_password"
  }'

# Use token for API calls
curl http://localhost:3000/api/dashboard \
  -H "X-Metabase-Session: YOUR_SESSION_TOKEN"
```

**Docker Management:**
```bash
# View logs
docker logs bpo-metabase -f

# Restart
docker restart bpo-metabase
```

---

### 7. Prefect (Workflow Orchestration)

**Container:** `bpo-prefect-server`
**Image:** `prefecthq/prefect:3.1.9-python3.11`
**Status:** ✅ Running

**Connection Details:**
```
UI:       http://localhost:4200
API:      http://localhost:4200/api
```

**Python Client:**
```python
from prefect import flow, task
from prefect.client import get_client

# Set Prefect API URL
import os
os.environ["PREFECT_API_URL"] = "http://localhost:4200/api"

# Create flow
@flow(name="document-processing-flow")
def process_documents():
    # Your flow logic
    pass

# Run flow
if __name__ == "__main__":
    process_documents()
```

**Docker Management:**
```bash
# View logs
docker logs bpo-prefect-server -f

# Restart
docker restart bpo-prefect-server
```

---

### 8. n8n (Automation Platform)

**Container:** `n8n`
**Image:** `n8nio/n8n:latest`
**Status:** ✅ Running

**Connection Details:**
```
URL:      http://localhost:5678
Email:    (Set during initial setup)
Password: (Set during initial setup)
```

**Webhook Endpoints:**
```
Webhook URL: http://localhost:5678/webhook/
Test URL:    http://localhost:5678/webhook-test/
```

**Docker Management:**
```bash
# View logs
docker logs n8n -f

# Restart
docker restart n8n
```

---

### 9. SearXNG (Meta-Search Engine)

**Container:** `searxng`
**Image:** `searxng/searxng:latest`
**Status:** ✅ Running

**Connection Details:**
```
URL:      http://localhost:8888
API:      http://localhost:8888/search
```

**API Usage:**
```bash
# Search query
curl "http://localhost:8888/search?q=foundever+customer+service&format=json"
```

**Docker Management:**
```bash
# View logs
docker logs searxng -f

# Restart
docker restart searxng
```

---

### 10. Homepage (Dashboard)

**Container:** `homepage` and `homepage-tailscale`
**Status:** ✅ Running

**Connection Details:**
```
Internal: http://localhost:3001
Tailscale: http://localhost:3002
```

**Purpose:** Central dashboard linking to all services

---

## Backend API Services

### 11. Document Skills API Server

**Process:** Python FastAPI (api_server.py)
**Status:** ✅ Running (PID 452329)

**Connection Details:**
```
URL:      http://localhost:8000
Docs:     http://localhost:8000/docs (Swagger UI)
Redoc:    http://localhost:8000/redoc
Health:   http://localhost:8000/
```

**API Endpoints:**
```
POST /api/generate-slide    - Generate slide with AI
POST /api/export-deck       - Export multiple slides to PPTX
GET  /api/health            - System health check
GET  /api/library/search    - Search slide library
GET  /api/kg/search         - Knowledge Graph search
```

**Python Client:**
```python
import httpx

async def generate_slide(variant: str, content: dict, theme: str = "foundever"):
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "http://localhost:8000/api/generate-slide",
            json={
                "variant": variant,
                "content": content,
                "theme": theme
            }
        )
        return response.json()

# Usage
result = await generate_slide(
    variant="bullets_simple",
    content={
        "title": "Key Benefits",
        "bullets": ["Fast", "Reliable", "Secure"]
    }
)
```

**Management:**
```bash
# Check process
ps aux | grep api_server.py

# View logs (if running in background)
tail -f api_server.log

# Restart
pkill -f "python3 api_server.py"
python3 /home/willard/document_skills_mcp/api_server.py &
```

---

### 12. Foundever MCP Server

**Process:** Python FastAPI (mcp_server_foundever.py)
**Status:** ✅ Running (PID 3770455)

**Connection Details:**
```
URL:      http://localhost:8420
MCP:      http://localhost:8420/mcp
Health:   http://localhost:8420/health
```

**MCP Tools Available:**
- Voice compliance checking
- Brand guidelines validation
- Content generation
- (See /mcp endpoint for full list)

**Management:**
```bash
# Check process
ps aux | grep mcp_server_foundever.py

# Restart
./start_foundever_server.sh
```

---

### 13. Slides MCP Server

**Process:** Python FastAPI (mcp_server_slides.py)
**Status:** ⚠️ Multiple instances running

**Connection Details:**
```
URL:      http://localhost:8425
MCP:      http://localhost:8425/mcp
```

**Environment Variables:**
```bash
PERPLEXITY_API_KEY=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
```

---

### 14. Agentic MCP Server

**Process:** Python FastAPI (mcp_server_agentic.py)
**Status:** Partially running

**Connection Details:**
```
URL:      http://localhost:8422
MCP:      http://localhost:8422/mcp
```

**Purpose:** Agentic AI orchestration (CrewAI integration)

---

## Frontend Services

### 15. Slide Editor (Vite Dev Server)

**Process:** npm/node (vite)
**Status:** ✅ Running (PID 3614762)

**Connection Details:**
```
URL:      http://localhost:5173
```

**Tech Stack:**
- React + TypeScript
- TLDraw (canvas)
- PPTXGenJS (PowerPoint generation)
- Vite (dev server)

**Management:**
```bash
# Navigate to project
cd /home/willard/document_skills_mcp/slide-editor

# Start dev server
npm run dev

# Build for production
npm run build

# Check process
ps aux | grep vite
```

---

## Service Access Summary

### For Remote Machines (Local Network)

**1. Update firewall rules:**
```bash
# Allow PostgreSQL
sudo ufw allow 5432/tcp

# Allow Qdrant
sudo ufw allow 6333/tcp

# Allow Ollama
sudo ufw allow 11434/tcp

# Allow Metabase
sudo ufw allow 3000/tcp

# Allow API servers
sudo ufw allow 8000/tcp
sudo ufw allow 8420/tcp
```

**2. Update service bindings:**

**PostgreSQL:** Already bound to 0.0.0.0:5432 ✅

**Qdrant:** Already exposed ✅

**API Server:** Change `api_server.py` line 378:
```python
# From
uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
# Already set to 0.0.0.0 ✅
```

**3. Connection from remote machine:**
```python
# Replace 'localhost' with server IP
conn = psycopg2.connect(
    host="192.168.1.100",  # Your server IP
    port=5432,
    database="bpo_enrichment",
    user="bpo_user",
    password="bpo_secure_password_2025"
)
```

---

## Service Accounts & Credentials

### PostgreSQL Accounts

| Username | Password | Databases | Access Level |
|----------|----------|-----------|--------------|
| `bpo_user` | `bpo_secure_password_2025` | `bpo_enrichment`, `bpo_intelligence` | Full (Read/Write/Admin) |
| `readonly_user` | `readonly_pass_2026` | `bpo_enrichment` | Read-only (to be created) |

### Metabase Accounts

| Email | Password | Role |
|-------|----------|------|
| `admin@foundever.com` | (Set during setup) | Admin |
| (Create viewers) | - | Viewer |

### API Keys

| Service | Key | Purpose |
|---------|-----|---------|
| Perplexity | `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` | AI content generation |

---

## Quick Reference

### All Listening Ports

| Port | Service | Protocol | Access |
|------|---------|----------|--------|
| 3000 | Metabase | HTTP | Web UI |
| 3001 | Homepage | HTTP | Web UI |
| 3002 | Homepage Tailscale | HTTP | Web UI |
| 4200 | Prefect | HTTP | Web UI + API |
| 5173 | Vite Dev Server | HTTP | Frontend |
| 5432 | PostgreSQL | PostgreSQL | Database |
| 5678 | n8n | HTTP | Web UI + Webhooks |
| 6333 | Qdrant | HTTP | Vector DB API |
| 6334 | Qdrant | gRPC | Vector DB |
| 6379 | Redis | Redis | Cache/Queue |
| 6380 | Redis (Agent) | Redis | Agent Memory |
| 8000 | Document API | HTTP | REST API |
| 8420 | Foundever MCP | HTTP | MCP Server |
| 8422 | Agentic MCP | HTTP | MCP Server |
| 8425 | Slides MCP | HTTP | MCP Server |
| 8888 | SearXNG | HTTP | Search API |
| 11434 | Ollama | HTTP | LLM API |

### Service URLs (One-Click Access)

```
Metabase:      http://localhost:3000
Prefect:       http://localhost:4200
n8n:           http://localhost:5678
Qdrant:        http://localhost:6333/dashboard
API Docs:      http://localhost:8000/docs
Slide Editor:  http://localhost:5173
SearXNG:       http://localhost:8888
```

---

## Create Service Accounts Script

Save this as `/home/willard/document_skills_mcp/create_service_accounts.sh`:

```bash
#!/bin/bash
# Create read-only and service accounts for all databases

# PostgreSQL read-only user
docker exec bpo-postgres psql -U bpo_user -d bpo_enrichment -c "
  CREATE USER readonly_user WITH PASSWORD 'readonly_pass_2026';
  GRANT CONNECT ON DATABASE bpo_enrichment TO readonly_user;
  GRANT USAGE ON SCHEMA public TO readonly_user;
  GRANT SELECT ON ALL TABLES IN SCHEMA public TO readonly_user;
  ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON TABLES TO readonly_user;
"

# PostgreSQL read-write service account for external apps
docker exec bpo-postgres psql -U bpo_user -d bpo_enrichment -c "
  CREATE USER service_app WITH PASSWORD 'service_app_pass_2026';
  GRANT CONNECT ON DATABASE bpo_enrichment TO service_app;
  GRANT USAGE ON SCHEMA public TO service_app;
  GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO service_app;
  ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO service_app;
"

echo "Service accounts created successfully"
echo "readonly_user: readonly_pass_2026 (read-only)"
echo "service_app: service_app_pass_2026 (read-write)"
```

**Run it:**
```bash
chmod +x /home/willard/document_skills_mcp/create_service_accounts.sh
./create_service_accounts.sh
```

---

## Health Check Script

Save this as `/home/willard/document_skills_mcp/check_all_services.sh`:

```bash
#!/bin/bash
# Check health of all services

echo "=== Service Health Check ==="
echo ""

# PostgreSQL
echo -n "PostgreSQL (5432): "
pg_isready -h localhost -p 5432 && echo "✅" || echo "❌"

# Redis
echo -n "Redis (6379): "
redis-cli -h localhost -p 6379 ping > /dev/null 2>&1 && echo "✅" || echo "❌"

# Qdrant
echo -n "Qdrant (6333): "
curl -s http://localhost:6333/collections > /dev/null && echo "✅" || echo "❌"

# Ollama
echo -n "Ollama (11434): "
curl -s http://localhost:11434/api/tags > /dev/null && echo "✅" || echo "❌"

# Metabase
echo -n "Metabase (3000): "
curl -s http://localhost:3000 > /dev/null && echo "✅" || echo "❌"

# Prefect
echo -n "Prefect (4200): "
curl -s http://localhost:4200/api/health > /dev/null && echo "✅" || echo "❌"

# API Server
echo -n "Document API (8000): "
curl -s http://localhost:8000/ > /dev/null && echo "✅" || echo "❌"

# Frontend
echo -n "Slide Editor (5173): "
curl -s http://localhost:5173 > /dev/null && echo "✅" || echo "❌"

echo ""
echo "=== Docker Containers ==="
docker ps --format "table {{.Names}}\t{{.Status}}"
```

**Run it:**
```bash
chmod +x /home/willard/document_skills_mcp/check_all_services.sh
./check_all_services.sh
```

---

## Troubleshooting

### PostgreSQL Connection Issues

**Problem:** Can't connect to PostgreSQL
**Solution:**
```bash
# Check if running
docker ps | grep postgres

# Check logs
docker logs bpo-postgres -f

# Restart
docker restart bpo-postgres

# Test connection
psql -h localhost -p 5432 -U bpo_user -d bpo_enrichment
```

### Qdrant Not Responding

**Problem:** Qdrant API not accessible
**Solution:**
```bash
# Check container
docker ps | grep qdrant

# Check dashboard
curl http://localhost:6333/collections

# Restart
docker restart qdrant
```

### Ollama Model Not Found

**Problem:** Model not available
**Solution:**
```bash
# List models
ollama list

# Pull model
ollama pull llama3.2:3b

# Check service
systemctl status ollama
```

---

## Security Considerations

1. **Change Default Passwords:** All passwords shown are defaults - change them
2. **Use Firewall:** Only expose necessary ports to network
3. **Use VPN:** For remote access, prefer VPN over direct exposure
4. **Create Service Accounts:** Use read-only accounts where possible
5. **Rotate API Keys:** Regularly rotate Perplexity and other API keys
6. **Enable SSL:** Use SSL/TLS for production deployments

---

**Last Updated:** 2026-02-06
**Maintainer:** System Administrator
**Questions:** Check docs/ directory or service logs
