# Document Skills MCP - Quick Start Guide

**Easy startup for the Document Skills MCP Server with AI agents**

---

## One-Command Startup

```bash
./start_agentic_mcp.sh
```

That's it! The script will:
1. Auto-load required AI models
2. Check database connectivity
3. Verify ports
4. Start the MCP server

---

## Manual Model Loading (Optional)

If you want to pre-load models before starting:

```bash
./load_models.sh
```

This will:
- Check Ollama is running
- Load required models:
  - `qwen2.5:7b` - Fast classifier (4GB)
  - `gpt-oss:120b-analytics` - Complex analyzer (custom model)
  - `llava:7b` - Vision-language for Phase 0 (4GB)
- Show optional models available for future phases

---

## Required Models

### For MCP Server (Current)
- **qwen2.5:7b**: Fast document classification
  - Size: 4GB
  - Auto-pulled if missing

- **gpt-oss:120b-analytics**: Deep analysis
  - Custom model (built from Modelfile)
  - Auto-built if Modelfile.gpt-oss-120b exists

### For Phase 0 (When GPU Available)
- **llava:7b**: Vision-language model for component classification
  - Size: 4GB
  - Auto-pulled when needed

---

## Server Endpoints

Once started:

- **MCP**: http://localhost:8422/mcp/messages
- **Health**: http://localhost:8422/health
- **Info**: http://localhost:8422/

---

## Model Management

### List loaded models
```bash
ollama list
```

### Load optional model
```bash
ollama pull llava:7b
```

### Remove model
```bash
ollama rm <model-name>
```

### Build custom model
```bash
ollama create gpt-oss:120b-analytics -f Modelfile.gpt-oss-120b
```

---

## Stopping the Server

```bash
pkill -f mcp_server_agentic.py
```

---

## Troubleshooting

### Ollama not running
```bash
sudo systemctl start ollama
# or
ollama serve
```

### Models not loading
```bash
# Check Ollama status
curl http://localhost:11434/api/tags

# Manual pull
ollama pull qwen2.5:7b
```

### Port already in use
The startup script automatically kills any existing server on port 8422.

### Database connection failed
The server will start with reduced functionality if PostgreSQL is unavailable. Database features will be disabled but all document tools remain functional.

---

## Features

### Document Tools (22 tools)
- PDF: extract text, tables, merge, split, metadata
- XLSX: read, write, merge, format
- DOCX: read, write, track changes
- PPTX: read, write, format

### AI Tools (6 tools)
- Fast classification (17K docs/hour)
- Deep analysis with 2,506 Foundever solutions
- Multi-model routing
- Database-enriched responses
- Voice compliance checking
- Batch processing

---

## Logs

Server logs are saved to:
```
logs/agentic_mcp_YYYYMMDD_HHMMSS.log
```

Check latest log:
```bash
ls -lt logs/agentic_mcp_*.log | head -1
tail -f logs/agentic_mcp_*.log
```

---

## Development

### Phase 0: Slide Decomposition Engine
Worktree: `~/.config/superpowers/worktrees/document_skills_mcp/phase0-slide-decomposition`

Progress report: `/home/willard/Desktop/PHASE0_PROGRESS_AND_NEXT_STEPS.md`

### Phase 2: Templating System
Full templating system with 18 slide variants (4 strategies)

---

## Quick Test

```bash
# Test health endpoint
curl http://localhost:8422/health | python3 -m json.tool

# Test MCP tools
curl http://localhost:8422/ | python3 -m json.tool
```

---

**Ready for easy startup with automatic model loading!**
