#!/usr/bin/env bash
#
# Model Loader for Document Skills MCP
# ======================================
# Ensures all required AI models are loaded in Ollama before MCP startup
#

set -euo pipefail

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Warm-up configuration (loads models into VRAM)
WARMUP_MODELS="${WARMUP_MODELS:-true}"
WARMUP_PROMPT="${WARMUP_PROMPT:-ping}"
MODEL_KEEPALIVE="${MODEL_KEEPALIVE:-60m}"
GPT_OSS_NUM_GPU_LAYERS="${GPT_OSS_NUM_GPU_LAYERS:-${GPT_OSS_NUM_GPU:-}}"

# Required models with descriptions
declare -A MODELS=(
    ["qwen2.5:7b"]="Fast classifier for document processing (4GB)"
    ["gpt-oss:120b-analytics"]="Complex analyzer for deep analysis (custom model)"
    ["llava:7b"]="Vision-language model for image analysis (4GB) - Phase 0"
)

# Optional models (for future phases)
declare -A OPTIONAL_MODELS=(
    ["llava:13b"]="Larger vision-language model (8GB) - Phase 0 alternative"
)

echo -e "${BLUE}╔═══════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║  Document Skills MCP - Model Loader                     ║${NC}"
echo -e "${BLUE}╚═══════════════════════════════════════════════════════════╝${NC}"
echo

# Check if Ollama is running
echo -e "${YELLOW}[1/3] Checking Ollama service...${NC}"
if ! curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo -e "${RED}✗ Ollama is not running${NC}"
    echo
    echo "Please start Ollama first:"
    echo "  sudo systemctl start ollama"
    echo "  # or"
    echo "  ollama serve"
    exit 1
fi
echo -e "${GREEN}✓ Ollama is running${NC}"
echo

# VRAM status before warm-up
GPU_MEM_BEFORE=""
GPU_FREE_BEFORE=""
if command -v nvidia-smi > /dev/null 2>&1; then
    GPU_MEM_BEFORE=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits | head -1 || echo "")
    GPU_FREE_BEFORE=$(nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits | head -1 || echo "")
fi

# Get list of loaded models
LOADED_MODELS=$(ollama list 2>/dev/null | tail -n +2 | awk '{print $1}' || echo "")

# Check and load required models
echo -e "${YELLOW}[2/3] Checking required models...${NC}"
MISSING_MODELS=()
for model in "${!MODELS[@]}"; do
    description="${MODELS[$model]}"

    if echo "$LOADED_MODELS" | grep -q "^${model}$"; then
        # Get model size
        model_size=$(ollama list 2>/dev/null | grep "^${model}" | awk '{print $2}' || echo "unknown")
        echo -e "${GREEN}✓ $model${NC} - ${description} [$model_size]"
    else
        echo -e "${YELLOW}⚠ $model${NC} - ${description}"
        MISSING_MODELS+=("$model")
    fi
done
echo

# Handle custom gpt-oss model
if [[ " ${MISSING_MODELS[@]} " =~ " gpt-oss:120b-analytics " ]]; then
    echo -e "${YELLOW}Note: gpt-oss:120b-analytics is a custom model${NC}"
    echo "Checking for Modelfile and building..."

    if [ -f "Modelfile.gpt-oss-120b" ]; then
        echo -e "${BLUE}Building gpt-oss:120b-analytics from Modelfile...${NC}"
        if [ -n "$GPT_OSS_NUM_GPU_LAYERS" ]; then
            echo -e "${YELLOW}Using GPT_OSS_NUM_GPU_LAYERS=${GPT_OSS_NUM_GPU_LAYERS}${NC}"
            TMP_MODEFILE=$(mktemp)
            awk -v n="$GPT_OSS_NUM_GPU_LAYERS" '
                BEGIN { updated=0 }
                $1=="PARAMETER" && $2=="num_gpu" { print "PARAMETER num_gpu " n; updated=1; next }
                { print }
                END { if (!updated) print "PARAMETER num_gpu " n }
            ' Modelfile.gpt-oss-120b > "$TMP_MODEFILE"
            ollama create gpt-oss:120b-analytics -f "$TMP_MODEFILE"
            rm -f "$TMP_MODEFILE"
        else
            ollama create gpt-oss:120b-analytics -f Modelfile.gpt-oss-120b
        fi

        if [ $? -eq 0 ]; then
            echo -e "${GREEN}✓ gpt-oss:120b-analytics built successfully${NC}"
            # Remove from missing list
            MISSING_MODELS=("${MISSING_MODELS[@]/gpt-oss:120b-analytics/}")
        else
            echo -e "${RED}✗ Failed to build gpt-oss:120b-analytics${NC}"
        fi
    else
        echo -e "${YELLOW}⚠ Modelfile.gpt-oss-120b not found - skipping${NC}"
        echo "The MCP will run with reduced functionality"
    fi
    echo
fi

# Load missing models
if [ ${#MISSING_MODELS[@]} -gt 0 ]; then
    echo -e "${YELLOW}[3/3] Loading missing models...${NC}"

    for model in "${MISSING_MODELS[@]}"; do
        # Skip empty entries
        [ -z "$model" ] && continue

        # Skip custom models already handled
        [[ "$model" == "gpt-oss:120b-analytics" ]] && continue

        echo -e "${BLUE}Pulling $model...${NC}"
        if ollama pull "$model"; then
            echo -e "${GREEN}✓ $model loaded successfully${NC}"
        else
            echo -e "${RED}✗ Failed to load $model${NC}"
            echo "Please load manually: ollama pull $model"
        fi
        echo
    done
else
    echo -e "${YELLOW}[3/3] All required models loaded${NC}"
fi
echo

# Check optional models
echo -e "${BLUE}Optional models (for future phases):${NC}"
for model in "${!OPTIONAL_MODELS[@]}"; do
    description="${OPTIONAL_MODELS[$model]}"

    if echo "$LOADED_MODELS" | grep -q "^${model}$"; then
        model_size=$(ollama list 2>/dev/null | grep "^${model}" | awk '{print $2}' || echo "unknown")
        echo -e "  ${GREEN}✓ $model${NC} - ${description} [$model_size]"
    else
        echo -e "  ${YELLOW}○ $model${NC} - ${description} (not loaded)"
    fi
done
echo

# Refresh loaded models list after any pulls/builds
LOADED_MODELS=$(ollama list 2>/dev/null | tail -n +2 | awk '{print $1}' || echo "")

# Warm-up models to load into VRAM
if [ "$WARMUP_MODELS" = "true" ]; then
    echo -e "${YELLOW}Warming models into VRAM (keep_alive=${MODEL_KEEPALIVE})...${NC}"
    for model in "${!MODELS[@]}"; do
        if echo "$LOADED_MODELS" | grep -q "^${model}$"; then
            echo -e "${BLUE}Warm-up: $model${NC}"
            curl -s http://localhost:11434/api/generate \
                -d "{\"model\":\"${model}\",\"prompt\":\"${WARMUP_PROMPT}\",\"stream\":false,\"keep_alive\":\"${MODEL_KEEPALIVE}\",\"options\":{\"num_predict\":1}}" \
                > /dev/null || echo -e "${YELLOW}⚠ Warm-up failed for $model${NC}"
        fi
    done
    echo
else
    echo -e "${YELLOW}Model warm-up disabled (WARMUP_MODELS=false)${NC}"
    echo
fi

# VRAM status after warm-up
if command -v nvidia-smi > /dev/null 2>&1; then
    GPU_MEM_AFTER=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits | head -1 || echo "")
    GPU_FREE_AFTER=$(nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits | head -1 || echo "")
    echo -e "${BLUE}GPU memory (MB):${NC}"
    echo "  Used: ${GPU_MEM_BEFORE:-unknown} -> ${GPU_MEM_AFTER:-unknown}"
    echo "  Free: ${GPU_FREE_BEFORE:-unknown} -> ${GPU_FREE_AFTER:-unknown}"
    echo
fi

# Show active models if supported
if ollama ps > /dev/null 2>&1; then
    echo -e "${BLUE}Ollama active models (ps):${NC}"
    ollama ps
    echo
fi

# Final summary
echo -e "${GREEN}╔═══════════════════════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║  Model Loading Complete!                                 ║${NC}"
echo -e "${GREEN}╚═══════════════════════════════════════════════════════════╝${NC}"
echo

# Show loaded models
echo -e "${BLUE}Currently loaded models:${NC}"
ollama list
echo

echo -e "${BLUE}To start the MCP server:${NC}"
echo "  ./start_agentic_mcp.sh"
echo

# Model management tips
echo -e "${BLUE}Model Management:${NC}"
echo "  Load optional model:  ollama pull llava:7b"
echo "  Remove model:         ollama rm <model-name>"
echo "  List all models:      ollama list"
echo
