#!/bin/bash
# Check health of all services

echo "=== Service Health Check ==="
echo "Generated at: $(date)"
echo ""

# PostgreSQL
echo -n "PostgreSQL (5432): "
pg_isready -h localhost -p 5432 > /dev/null 2>&1 && echo "✅ Running" || echo "❌ Down"

# Redis (main)
echo -n "Redis (6379): "
redis-cli -h localhost -p 6379 ping > /dev/null 2>&1 && echo "✅ Running" || echo "❌ Down"

# Redis (agent memory)
echo -n "Redis Agent (6380): "
redis-cli -h localhost -p 6380 ping > /dev/null 2>&1 && echo "✅ Running" || echo "❌ Down"

# Qdrant
echo -n "Qdrant (6333): "
curl -s http://localhost:6333/collections > /dev/null 2>&1 && echo "✅ Running" || echo "❌ Down"

# Ollama
echo -n "Ollama (11434): "
curl -s http://localhost:11434/api/tags > /dev/null 2>&1 && echo "✅ Running" || echo "❌ Down"

# Metabase
echo -n "Metabase (3000): "
curl -s http://localhost:3000 > /dev/null 2>&1 && echo "✅ Running" || echo "❌ Down"

# Prefect
echo -n "Prefect (4200): "
curl -s http://localhost:4200/api/health > /dev/null 2>&1 && echo "✅ Running" || echo "❌ Down"

# n8n
echo -n "n8n (5678): "
curl -s http://localhost:5678 > /dev/null 2>&1 && echo "✅ Running" || echo "❌ Down"

# SearXNG
echo -n "SearXNG (8888): "
curl -s http://localhost:8888 > /dev/null 2>&1 && echo "✅ Running" || echo "❌ Down"

# Document API Server
echo -n "Document API (8000): "
curl -s http://localhost:8000/ > /dev/null 2>&1 && echo "✅ Running" || echo "❌ Down"

# Foundever MCP Server
echo -n "Foundever MCP (8420): "
curl -s http://localhost:8420/health > /dev/null 2>&1 && echo "✅ Running" || echo "❌ Down"

# Slide Editor Frontend
echo -n "Slide Editor (5173): "
curl -s http://localhost:5173 > /dev/null 2>&1 && echo "✅ Running" || echo "❌ Down"

echo ""
echo "=== Docker Containers ==="
docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}" | head -20

echo ""
echo "=== Port Summary ==="
echo "Database Services:"
echo "  PostgreSQL:    localhost:5432"
echo "  Redis:         localhost:6379"
echo "  Redis Agent:   localhost:6380"
echo "  Qdrant:        localhost:6333"
echo ""
echo "Web Interfaces:"
echo "  Metabase:      http://localhost:3000"
echo "  Prefect:       http://localhost:4200"
echo "  n8n:           http://localhost:5678"
echo "  Slide Editor:  http://localhost:5173"
echo "  Qdrant UI:     http://localhost:6333/dashboard"
echo "  API Docs:      http://localhost:8000/docs"
echo ""
echo "API Services:"
echo "  Document API:  http://localhost:8000"
echo "  Foundever MCP: http://localhost:8420"
echo "  Ollama LLM:    http://localhost:11434"
echo "  SearXNG:       http://localhost:8888"
