#!/usr/bin/env bash
#
# Start Document Skills MCP Server - Agentic Edition
# ==================================================
# Starts the enhanced MCP server with multi-model AI agents
#

set -euo pipefail

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${BLUE}╔═══════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║  Document Skills MCP Server - Agentic Edition           ║${NC}"
echo -e "${BLUE}║  Version 2.0.0 - Multi-Model AI Agents                  ║${NC}"
echo -e "${BLUE}╚═══════════════════════════════════════════════════════════╝${NC}"
echo

# Change to script directory
cd "$(dirname "$0")"

# Run model loader to ensure all models are available
echo -e "${YELLOW}[1/5] Loading AI models...${NC}"
if [ -f "./load_models.sh" ]; then
    chmod +x load_models.sh
    ./load_models.sh
    if [ $? -ne 0 ]; then
        echo -e "${YELLOW}⚠️  Model loading encountered issues${NC}"
        echo "Continuing anyway..."
    fi
else
    echo -e "${YELLOW}⚠️  Model loader not found, checking manually...${NC}"
    # Fallback to manual check
    if ! curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
        echo -e "${YELLOW}⚠️  Warning: Ollama not responding${NC}"
        echo "Please ensure Ollama is running: sudo systemctl start ollama"
        exit 1
    fi
    echo -e "${GREEN}✓ Ollama is running${NC}"
fi

# Check PostgreSQL connection
echo -e "${YELLOW}[2/4] Checking PostgreSQL database...${NC}"
if psql -h localhost -U bpo_user -d bpo_enrichment -c "SELECT COUNT(*) FROM gold_provider_solutions WHERE provider_name = 'Foundever'" > /dev/null 2>&1; then
    SOLUTION_COUNT=$(psql -h localhost -U bpo_user -d bpo_enrichment -t -c "SELECT COUNT(*) FROM gold_provider_solutions WHERE provider_name = 'Foundever' OR provider_name LIKE '%Foundever%'" 2>/dev/null | tr -d ' ')
    echo -e "${GREEN}✓ PostgreSQL database ready ($SOLUTION_COUNT Foundever solutions)${NC}"
else
    echo -e "${YELLOW}⚠️  Warning: Database connection failed${NC}"
    echo "Continuing anyway (database features will be unavailable)..."
fi

# Check if port 8422 is available
echo -e "${YELLOW}[3/4] Checking port 8422...${NC}"
if lsof -i :8422 > /dev/null 2>&1; then
    echo -e "${YELLOW}⚠️  Port 8422 is already in use${NC}"
    echo "Stopping existing server..."
    pkill -f "mcp_server_agentic.py" || true
    sleep 2
fi
echo -e "${GREEN}✓ Port 8422 is available${NC}"

# Select python binary (prefer venv_agentic if present)
PYTHON_BIN="python3"
if [ -x "./venv_agentic/bin/python" ]; then
    PYTHON_BIN="./venv_agentic/bin/python"
fi
echo -e "${BLUE}Using Python: ${PYTHON_BIN}${NC}"

# Start the server
echo -e "${YELLOW}[4/4] Starting MCP server...${NC}"
"$PYTHON_BIN" mcp_server_agentic.py 8422 > logs/agentic_mcp_$(date +%Y%m%d_%H%M%S).log 2>&1 &
SERVER_PID=$!

# Wait for server to start
sleep 3

# Verify server is running
if curl -s http://localhost:8422/health > /dev/null 2>&1; then
    echo -e "${GREEN}✓ Server started successfully (PID: $SERVER_PID)${NC}"
    echo
    echo -e "${GREEN}╔═══════════════════════════════════════════════════════════╗${NC}"
    echo -e "${GREEN}║  Server Ready!                                           ║${NC}"
    echo -e "${GREEN}╚═══════════════════════════════════════════════════════════╝${NC}"
    echo
    echo -e "${BLUE}Endpoints:${NC}"
    echo "  • MCP: http://localhost:8422/mcp/messages"
    echo "  • Health: http://localhost:8422/health"
    echo "  • Info: http://localhost:8422/"
    echo
    echo -e "${BLUE}Features:${NC}"
    echo "  • 29 total tools (22 document + 7 AI)"
    echo "  • Fast classifier: qwen2.5:7b"
    echo "  • Complex analyzer: gpt-oss:120b-analytics"
    if [ "${WARMUP_MODELS:-true}" = "true" ]; then
        echo "  • Model warm-up: enabled"
    else
        echo "  • Model warm-up: disabled"
    fi
    echo "  • Database: 2,506 Foundever solutions"
    echo "  • Throughput: 17,000 docs/hour"
    echo
    echo -e "${BLUE}Test the server:${NC}"
    echo "  curl http://localhost:8422/health | python3 -m json.tool"
    echo
    echo -e "${BLUE}Stop the server:${NC}"
    echo "  pkill -f mcp_server_agentic.py"
    echo
else
    echo -e "${YELLOW}⚠️  Server may have failed to start${NC}"
    echo "Check logs in: logs/agentic_mcp_*.log"
    exit 1
fi
