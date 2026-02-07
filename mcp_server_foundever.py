#!/usr/bin/env python3
"""
Foundever MCP Server - Unified Edition
=======================================
Production-ready MCP server consolidating all Foundever capabilities:
- Document processing (PDF, XLSX, DOCX, PPTX)
- Agentic AI analysis (multi-model classification, database enrichment)
- AI-enhanced slide generation from library
- Knowledge Graph semantic search and recommendations

Features:
- 22 document manipulation tools (PDF, XLSX, DOCX, PPTX)
- 7 agentic AI tools (fast/complex classification, database search, CrewAI)
- 7 slide generation tools (generate, search, batch, preview)
- 7 Knowledge Graph tools (semantic search, multi-factor recommendations, context)
- Multi-model AI routing (qwen2.5:7b + gpt-oss:120b-analytics)
- Database integration (2,506 Foundever solutions)
- Slide library (912 indexed slides)
- Knowledge Graph (844 nodes: 799 slides, 25 topics, 10 categories, 10 variables)
- Claude 3.5 Sonnet enhanced content mapping

Endpoint: http://localhost:8420/mcp
Total Tools: 43
"""

import asyncio
import json
import logging
import os
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

import uvicorn
from mcp.server import Server
from mcp.server.sse import SseServerTransport
from mcp.types import TextContent, Tool
from starlette.applications import Starlette
from starlette.responses import JSONResponse, FileResponse
from starlette.routing import Route

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

# Import security utilities
from security import (
    SecurityError,
    safe_subprocess_run,
    sanitize_error_message,
    validate_cols,
    validate_page_ranges,
    validate_path,
    validate_track_changes,
)

# Import agentic AI components
try:
    from agentic.agents.fast_classifier import FastClassifierAgent
    from agentic.agents.classification_agent import ClassificationAgent
    from agentic.agents.voice_compliance_agent import VoiceComplianceAgent
    from agentic.agents.database_agent import DatabaseIntegrationAgent
    from agentic.orchestration.multi_model_crew import MultiModelCrew
    AGENTIC_IMPORTS_AVAILABLE = True
except ImportError as e:
    logging.warning(f"Agentic imports failed: {e}")
    AGENTIC_IMPORTS_AVAILABLE = False

# Import slide generation components
try:
    from slide_library_indexer import SlideLibraryIndexer
    from variable_detector import VariableDetector
    from content_mapper import ContentMapper
    from slide_generator import SlideGenerator
    SLIDE_IMPORTS_AVAILABLE = True
except ImportError as e:
    logging.warning(f"Slide generation imports failed: {e}")
    SLIDE_IMPORTS_AVAILABLE = False

# Import Knowledge Graph components
try:
    from mcp_kg_tools import get_kg_tools
    KG_IMPORTS_AVAILABLE = True
except ImportError as e:
    logging.warning(f"Knowledge Graph imports failed: {e}")
    KG_IMPORTS_AVAILABLE = False

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("mcp-foundever")

BASE_DIR = Path(__file__).parent
DEBUG_MODE = os.environ.get("DEBUG_MODE", "false").lower() == "true"

# Slide library configuration
LIBRARY_PATH = BASE_DIR / "Slide Library"
OUTPUT_DIR = Path("/tmp/mcp_generated_slides")
OUTPUT_DIR.mkdir(exist_ok=True)

# ============================================================================
# AGENTIC AI INITIALIZATION
# ============================================================================

AGENTS_AVAILABLE = False
CREWAI_AVAILABLE = False
fast_classifier = None
complex_classifier = None
voice_agent = None
db_agent = None
multi_model_crew = None
crewai_orchestrator = None

if AGENTIC_IMPORTS_AVAILABLE:
    logger.info("Initializing agentic AI agents...")
    try:
        fast_classifier = FastClassifierAgent()
        complex_classifier = ClassificationAgent(model="gpt-oss:120b-analytics")
        voice_agent = VoiceComplianceAgent(mcp_url="http://127.0.0.1:8420")
        db_agent = DatabaseIntegrationAgent()
        multi_model_crew = MultiModelCrew(
            fast_classifier=fast_classifier,
            complex_classifier=complex_classifier,
            voice_agent=voice_agent,
            db_agent=db_agent
        )

        # Try to initialize CrewAI orchestrator
        try:
            from agentic.orchestration.crewai_orchestrator import CrewAIOrchestrator
            crewai_orchestrator = CrewAIOrchestrator(
                fast_classifier=fast_classifier,
                complex_classifier=complex_classifier,
                voice_agent=voice_agent,
                db_agent=db_agent,
            )
            CREWAI_AVAILABLE = True
            logger.info("  - CrewAI orchestration: available")
        except Exception as crew_err:
            logger.warning(f"CrewAI orchestration disabled: {crew_err}")

        logger.info("✅ Agentic AI agents initialized successfully")
        logger.info("  - Fast classifier: qwen2.5:7b")
        logger.info("  - Complex analyzer: gpt-oss:120b-analytics")
        logger.info("  - Database: 2,506 Foundever solutions")
        logger.info("  - Expected throughput: 17,000 docs/hour")
        AGENTS_AVAILABLE = True
    except Exception as e:
        logger.error(f"Failed to initialize agentic agents: {e}")
else:
    logger.warning("Agentic AI components not available")

# ============================================================================
# SLIDE GENERATION SYSTEM INITIALIZATION
# ============================================================================

SLIDES_AVAILABLE = False
generator = None
indexer = None
variable_detector = None

if SLIDE_IMPORTS_AVAILABLE:
    logger.info("Initializing slide generation system...")
    try:
        # Initialize generator with AI enhancement if API key available
        api_key = os.getenv("PERPLEXITY_API_KEY") or os.getenv("OPENROUTER_API_KEY")
        enable_ai = bool(api_key)

        generator = SlideGenerator(
            library_path=LIBRARY_PATH,
            api_key=api_key if enable_ai else None
        )

        # Use generator's internal components
        indexer = generator.indexer
        variable_detector = generator.detector

        slide_count = len(generator.indexer.index_data.get('slides', []))
        logger.info("✅ Slide generation system initialized")
        logger.info(f"  - Library: {LIBRARY_PATH}")
        logger.info(f"  - Indexed slides: {slide_count}")
        logger.info(f"  - AI enhancement: {'enabled (Claude 3.5 Sonnet)' if generator.mapper else 'disabled (code-only mode)'}")
        logger.info(f"  - Output directory: {OUTPUT_DIR}")
        SLIDES_AVAILABLE = True
    except Exception as e:
        logger.error(f"❌ Failed to initialize slide generation system: {e}")
else:
    logger.warning("Slide generation components not available")

# ============================================================================
# KNOWLEDGE GRAPH SYSTEM INITIALIZATION
# ============================================================================

KG_AVAILABLE = False
kg_tools = None

if KG_IMPORTS_AVAILABLE:
    logger.info("Initializing Knowledge Graph system...")
    try:
        kg_tools = get_kg_tools()

        if kg_tools.initialized:
            KG_AVAILABLE = True
            logger.info("✅ Knowledge Graph system initialized")
            logger.info(f"  - Total nodes: {len(kg_tools.kg_loader.nodes)}")
            logger.info(f"  - Topics: {len(kg_tools.kg_loader.get_nodes_by_type('topic'))}")
            logger.info(f"  - Categories: {len(kg_tools.kg_loader.get_nodes_by_type('category'))}")
            logger.info(f"  - Slides: {len(kg_tools.kg_loader.get_nodes_by_type('slide'))}")
            logger.info(f"  - Variables: {len(kg_tools.kg_loader.get_nodes_by_type('variable'))}")
        else:
            logger.warning("Knowledge Graph loaded but not initialized")
    except Exception as e:
        logger.error(f"❌ Failed to initialize Knowledge Graph: {e}")
else:
    logger.warning("Knowledge Graph components not available")

# ============================================================================
# IMPORT ORIGINAL DOCUMENT TOOLS
# ============================================================================

# Import all original document manipulation functions
from mcp_server import (
    # PDF tools
    pdf_extract_text,
    pdf_extract_tables,
    pdf_merge,
    pdf_split,
    pdf_metadata,
    # XLSX tools
    xlsx_read,
    xlsx_analyze,
    xlsx_write,
    xlsx_to_csv,
    # DOCX tools
    docx_extract_text,
    docx_to_markdown,
    docx_metadata,
    docx_unpack,
    docx_pack,
    # PPTX tools
    pptx_extract_text,
    pptx_to_markdown,
    pptx_thumbnails,
    pptx_inventory,
    pptx_replace,
    pptx_metadata,
    pptx_unpack,
    pptx_pack,
    # Original tools list
    TOOLS as ORIGINAL_TOOLS
)

# ============================================================================
# AGENTIC AI TOOLS
# ============================================================================

async def ai_classify_document(file_path: str, use_fast: bool = True) -> str:
    """Classify document using AI (fast or complex model)."""
    if not AGENTS_AVAILABLE:
        return json.dumps({"error": "Agentic AI not available"}, indent=2)

    try:
        safe_path = validate_path(file_path, must_exist=True)

        agent = fast_classifier if use_fast else complex_classifier
        model_name = "qwen2.5:7b (fast)" if use_fast else "gpt-oss:120b-analytics (complex)"

        result = agent.classify(safe_path)

        if result.get('success'):
            return json.dumps({
                "success": True,
                "document": result.get('document'),
                "classification": result.get('classification'),
                "model": model_name,
                "agent": "FastClassifierAgent" if use_fast else "ClassificationAgent"
            }, indent=2)
        else:
            return json.dumps({
                "success": False,
                "error": result.get('error', 'Classification failed'),
                "document": result.get('document')
            }, indent=2)

    except SecurityError as e:
        return json.dumps({"error": sanitize_error_message(e, DEBUG_MODE)}, indent=2)
    except Exception as e:
        logger.exception(f"Error classifying document {file_path}")
        return json.dumps({"error": str(e)}, indent=2)


async def ai_analyze_with_database(file_path: str) -> str:
    """Analyze document with classification + database enrichment."""
    if not AGENTS_AVAILABLE:
        return json.dumps({"error": "Agentic AI not available"}, indent=2)

    try:
        safe_path = validate_path(file_path, must_exist=True)

        # Classify document
        classification = await fast_classifier.classify_async(safe_path)

        if not classification.get('success'):
            return json.dumps({
                "success": False,
                "error": "Classification failed"
            }, indent=2)

        # Get category
        category = classification['classification'].get('category', 'Other')

        # Query database for related solutions
        solutions = db_agent.find_solutions_by_category(category)

        return json.dumps({
            "success": True,
            "document": classification.get('document'),
            "classification": classification.get('classification'),
            "related_solutions": {
                "count": len(solutions),
                "category": category,
                "top_3": solutions[:3] if solutions else []
            },
            "model": "qwen2.5:7b + PostgreSQL"
        }, indent=2)

    except SecurityError as e:
        return json.dumps({"error": sanitize_error_message(e, DEBUG_MODE)}, indent=2)
    except Exception as e:
        logger.exception(f"Error analyzing document {file_path}")
        return json.dumps({"error": str(e)}, indent=2)


async def ai_batch_classify(directory: str, max_concurrent: int = 5) -> str:
    """Batch classify all documents in a directory."""
    if not AGENTS_AVAILABLE:
        return json.dumps({"error": "Agentic AI not available"}, indent=2)

    try:
        safe_dir = validate_path(directory, must_exist=True)

        # Find all documents
        extensions = ['.pdf', '.docx', '.pptx', '.xlsx']
        documents = []
        for ext in extensions:
            documents.extend(list(safe_dir.rglob(f'*{ext}')))

        if not documents:
            return json.dumps({
                "success": False,
                "error": f"No documents found in {directory}"
            }, indent=2)

        # Batch classify
        results = await fast_classifier.classify_batch(documents, max_concurrent=max_concurrent)

        # Summarize
        successful = sum(1 for r in results if r.get('success'))
        categories = {}
        for r in results:
            if r.get('success'):
                cat = r['classification'].get('category', 'Other')
                categories[cat] = categories.get(cat, 0) + 1

        return json.dumps({
            "success": True,
            "total_documents": len(documents),
            "classified": successful,
            "failed": len(documents) - successful,
            "categories": categories,
            "model": "qwen2.5:7b (batch)",
            "results": results
        }, indent=2)

    except SecurityError as e:
        return json.dumps({"error": sanitize_error_message(e, DEBUG_MODE)}, indent=2)
    except Exception as e:
        logger.exception(f"Error batch classifying directory {directory}")
        return json.dumps({"error": str(e)}, indent=2)


async def ai_intelligent_routing(file_path: str) -> str:
    """Process document with intelligent multi-model routing."""
    if not AGENTS_AVAILABLE:
        return json.dumps({"error": "Agentic AI not available"}, indent=2)

    try:
        safe_path = validate_path(file_path, must_exist=True)

        # Use multi-model crew for intelligent routing
        result = await multi_model_crew.process_with_routing([safe_path], max_concurrent=1)

        if result['results']:
            doc_result = result['results'][0]
            return json.dumps({
                "success": doc_result.get('success', False),
                "document": doc_result.get('document'),
                "classification": doc_result.get('classification'),
                "related_solutions": doc_result.get('related_solutions', 0),
                "model_used": doc_result.get('model'),
                "routing_decision": doc_result.get('routing'),
                "metrics": {
                    "processing_time": result['metrics']['avg_time_per_doc'],
                    "throughput_potential": result['metrics']['throughput_per_hour']
                }
            }, indent=2)
        else:
            return json.dumps({"success": False, "error": "No results"}, indent=2)

    except SecurityError as e:
        return json.dumps({"error": sanitize_error_message(e, DEBUG_MODE)}, indent=2)
    except Exception as e:
        logger.exception(f"Error with intelligent routing for {file_path}")
        return json.dumps({"error": str(e)}, indent=2)


async def ai_crewai_orchestration(file_path: str) -> str:
    """Full orchestration using CrewAI (classification + voice + DB)."""
    if not AGENTS_AVAILABLE:
        return json.dumps({"error": "Agentic AI not available"}, indent=2)
    if not CREWAI_AVAILABLE or crewai_orchestrator is None:
        return json.dumps({
            "error": "CrewAI orchestration not available. "
                     "Set OPENROUTER_API_KEY or OPENAI_API_KEY and restart."
        }, indent=2)

    try:
        safe_path = validate_path(file_path, must_exist=True)
        result = await crewai_orchestrator.run(str(safe_path))
        return json.dumps({
            "success": True,
            "pipeline": "crewai",
            **result
        }, indent=2)

    except SecurityError as e:
        return json.dumps({"error": sanitize_error_message(e, DEBUG_MODE)}, indent=2)
    except Exception as e:
        logger.exception(f"Error with CrewAI orchestration for {file_path}")
        return json.dumps({"error": str(e)}, indent=2)


async def ai_database_search(category: str) -> str:
    """Search Foundever solutions database by category."""
    if not AGENTS_AVAILABLE:
        return json.dumps({"error": "Agentic AI not available"}, indent=2)

    try:
        solutions = db_agent.find_solutions_by_category(category)

        return json.dumps({
            "success": True,
            "category": category,
            "count": len(solutions),
            "solutions": solutions
        }, indent=2)

    except Exception as e:
        logger.exception(f"Error searching database for category {category}")
        return json.dumps({"error": str(e)}, indent=2)


async def ai_get_all_solutions(limit: int = 100) -> str:
    """Get all Foundever solutions from database."""
    if not AGENTS_AVAILABLE:
        return json.dumps({"error": "Agentic AI not available"}, indent=2)

    try:
        solutions = db_agent.get_foundever_solutions(limit=limit)

        return json.dumps({
            "success": True,
            "count": len(solutions),
            "limit": limit,
            "solutions": solutions
        }, indent=2)

    except Exception as e:
        logger.exception("Error getting all solutions from database")
        return json.dumps({"error": str(e)}, indent=2)


AGENTIC_TOOLS = [
    Tool(
        name="ai_classify_document",
        description="AI-powered document classification using multi-model architecture. Fast (qwen2.5:7b) or complex (gpt-oss:120b) mode. Returns category, confidence, and keywords.",
        inputSchema={
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "Path to document file (PDF, DOCX, PPTX, XLSX)"
                },
                "use_fast": {
                    "type": "boolean",
                    "description": "Use fast model (qwen2.5:7b) vs complex (gpt-oss:120b). Default: true",
                    "default": True
                }
            },
            "required": ["file_path"]
        }
    ),
    Tool(
        name="ai_analyze_with_database",
        description="Comprehensive document analysis with AI classification + database enrichment. Returns classification, related Foundever solutions, and recommendations.",
        inputSchema={
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "Path to document file"
                }
            },
            "required": ["file_path"]
        }
    ),
    Tool(
        name="ai_batch_classify",
        description="Batch classify all documents in a directory. Processes up to 17,000 docs/hour with intelligent parallel execution.",
        inputSchema={
            "type": "object",
            "properties": {
                "directory": {
                    "type": "string",
                    "description": "Directory containing documents to classify"
                },
                "max_concurrent": {
                    "type": "integer",
                    "description": "Maximum concurrent classifications (default: 5)",
                    "default": 5
                }
            },
            "required": ["directory"]
        }
    ),
    Tool(
        name="ai_intelligent_routing",
        description="Process document with intelligent multi-model routing. Automatically selects best model (fast vs complex) based on document complexity.",
        inputSchema={
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "Path to document file"
                }
            },
            "required": ["file_path"]
        }
    ),
    Tool(
        name="ai_crewai_orchestration",
        description="CrewAI-based orchestration: classification + voice + database enrichment with structured outputs. Requires OPENROUTER_API_KEY or OPENAI_API_KEY.",
        inputSchema={
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "Path to document file"
                }
            },
            "required": ["file_path"]
        }
    ),
    Tool(
        name="ai_database_search",
        description="Search Foundever solutions database by category. Access 2,506 provider solutions.",
        inputSchema={
            "type": "object",
            "properties": {
                "category": {
                    "type": "string",
                    "description": "Category to search (e.g., EverSuite, RPA, Compliance/Security)"
                }
            },
            "required": ["category"]
        }
    ),
    Tool(
        name="ai_get_all_solutions",
        description="Get all Foundever solutions from database with optional limit.",
        inputSchema={
            "type": "object",
            "properties": {
                "limit": {
                    "type": "integer",
                    "description": "Maximum number of solutions to return (default: 100)",
                    "default": 100
                }
            }
        }
    )
]

# ============================================================================
# SLIDE GENERATION TOOLS
# ============================================================================

async def handle_generate_slide(args: Dict) -> Dict:
    """Generate a single slide."""
    if not SLIDES_AVAILABLE:
        return {"success": False, "error": "Slide generation system not available"}

    topic = args["topic"]
    user_content = args["user_content"]
    output_filename = args.get("output_filename", "generated_slide.pptx")

    # Generate output path
    output_path = OUTPUT_DIR / output_filename

    # Generate slide
    result = generator.generate_slide(
        topic=topic,
        user_content=user_content,
        output_path=output_path
    )

    if result["success"]:
        result["output_path"] = str(output_path)
        result["download_url"] = f"/slides/{output_filename}"
        result["ai_enhanced"] = bool(generator.mapper)

    return result


async def handle_search_library(args: Dict) -> Dict:
    """Search the slide library."""
    if not SLIDES_AVAILABLE:
        return {"success": False, "error": "Slide generation system not available"}

    query = args["query"]
    max_results = args.get("max_results", 10)

    # Search using generator's indexer
    results = generator.indexer.search(query=query, max_results=max_results)

    return {
        "success": True,
        "query": query,
        "total_results": len(results),
        "results": results[:max_results]
    }


async def handle_detect_variables(args: Dict) -> Dict:
    """Detect variables in a slide."""
    if not SLIDES_AVAILABLE:
        return {"success": False, "error": "Slide generation system not available"}

    slide_id = args["slide_id"]

    # Find slide in index
    slide_data = None
    for slide in generator.indexer.index_data.get("slides", []):
        if slide["id"] == slide_id:
            slide_data = slide
            break

    if not slide_data:
        return {
            "success": False,
            "error": f"Slide not found: {slide_id}"
        }

    # Load slide and detect variables
    slide_path = Path(slide_data["path"])
    analysis = generator.detector.analyze_slide(slide_path)

    # Extract variable types
    variable_types = set()
    for component in analysis["components"]:
        classification = component["classification"]
        if classification["type"] == "variable" and classification["variable_type"]:
            variable_types.add(classification["variable_type"])

    return {
        "success": True,
        "slide_id": slide_id,
        "slide_path": str(slide_path),
        "variables": {
            "total_components": analysis["summary"]["total_components"],
            "variable_count": analysis["summary"]["variable_count"],
            "variable_types": sorted(list(variable_types))
        },
        "analysis": analysis
    }


async def handle_library_stats(args: Dict) -> Dict:
    """Get library statistics."""
    if not SLIDES_AVAILABLE:
        return {"success": False, "error": "Slide generation system not available"}

    index_data = generator.indexer.index_data

    # Calculate statistics
    total_slides = len(index_data.get("slides", []))
    categories = {}
    for slide in index_data.get("slides", []):
        category = slide.get("category", "Unknown")
        categories[category] = categories.get(category, 0) + 1

    return {
        "success": True,
        "statistics": {
            "total_slides": total_slides,
            "categories": len(categories),
            "variants": index_data.get("summary", {}).get("total_variants", 0),
            "category_breakdown": categories,
            "library_path": str(LIBRARY_PATH),
            "ai_enhanced": bool(generator.mapper)
        }
    }


async def handle_batch_generate(args: Dict) -> Dict:
    """Generate multiple slides."""
    if not SLIDES_AVAILABLE:
        return {"success": False, "error": "Slide generation system not available"}

    slides = args["slides"]

    results = []
    for i, slide_spec in enumerate(slides):
        output_filename = slide_spec.get("output_filename", f"slide_{i+1}.pptx")
        output_path = OUTPUT_DIR / output_filename

        result = generator.generate_slide(
            topic=slide_spec["topic"],
            user_content=slide_spec["user_content"],
            output_path=output_path
        )

        if result["success"]:
            result["output_path"] = str(output_path)
            result["download_url"] = f"/slides/{output_filename}"
            result["ai_enhanced"] = bool(generator.mapper)

        results.append({
            "index": i,
            "topic": slide_spec["topic"],
            "result": result
        })

    success_count = sum(1 for r in results if r["result"]["success"])

    return {
        "success": True,
        "total_slides": len(slides),
        "successful": success_count,
        "failed": len(slides) - success_count,
        "ai_enhanced": bool(generator.mapper),
        "results": results
    }


async def handle_preview_slide(args: Dict) -> Dict:
    """Get slide preview metadata."""
    if not SLIDES_AVAILABLE:
        return {"success": False, "error": "Slide generation system not available"}

    filename = args["filename"]
    filepath = OUTPUT_DIR / filename

    if not filepath.exists():
        return {
            "success": False,
            "error": f"Slide not found: {filename}"
        }

    # Load slide and extract metadata
    from pptx import Presentation
    prs = Presentation(filepath)

    slide_count = len(prs.slides)
    metadata = {
        "filename": filename,
        "path": str(filepath),
        "size_bytes": filepath.stat().st_size,
        "slide_count": slide_count,
        "download_url": f"/slides/{filename}"
    }

    # Extract first slide info
    if slide_count > 0:
        first_slide = prs.slides[0]
        metadata["first_slide"] = {
            "shape_count": len(first_slide.shapes),
            "has_title": any(shape.has_text_frame and shape.text for shape in first_slide.shapes)
        }

    return {
        "success": True,
        "metadata": metadata
    }


async def handle_compare_slides(args: Dict) -> Dict:
    """Compare generated slide to source."""
    if not SLIDES_AVAILABLE:
        return {"success": False, "error": "Slide generation system not available"}

    generated_filename = args["generated_filename"]
    source_slide_id = args["source_slide_id"]

    # Find source slide
    source_data = None
    for slide in generator.indexer.index_data.get("slides", []):
        if slide["id"] == source_slide_id:
            source_data = slide
            break

    if not source_data:
        return {
            "success": False,
            "error": f"Source slide not found: {source_slide_id}"
        }

    # Get paths
    generated_path = OUTPUT_DIR / generated_filename
    source_path = Path(source_data["path"])

    if not generated_path.exists():
        return {
            "success": False,
            "error": f"Generated slide not found: {generated_filename}"
        }

    # Use generator's comparison method
    comparison = generator.compare_slides(source_path, generated_path)

    return {
        "success": True,
        "source_slide_id": source_slide_id,
        "generated_filename": generated_filename,
        "comparison": comparison
    }


SLIDE_TOOLS = [
    Tool(
        name="generate_slide",
        description="Generate a PowerPoint slide from a topic and user content using AI-enhanced variant selection from 912-slide library",
        inputSchema={
            "type": "object",
            "properties": {
                "topic": {
                    "type": "string",
                    "description": "The slide topic (e.g., 'customer service', 'qa automation', 'compliance')"
                },
                "user_content": {
                    "type": "object",
                    "description": "User content to map to slide variables (e.g., {client_name: 'Acme Corp', year: '2024'})",
                    "additionalProperties": True
                },
                "output_filename": {
                    "type": "string",
                    "description": "Output filename (without path, e.g., 'my_slide.pptx')",
                    "default": "generated_slide.pptx"
                }
            },
            "required": ["topic", "user_content"]
        }
    ),
    Tool(
        name="search_library",
        description="Search the slide library for matching slides by topic or keywords. 912 indexed slides available.",
        inputSchema={
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Search query (topic, keywords, or description)"
                },
                "max_results": {
                    "type": "integer",
                    "description": "Maximum number of results to return",
                    "default": 10
                }
            },
            "required": ["query"]
        }
    ),
    Tool(
        name="detect_variables",
        description="Detect variables in a slide from the library (client names, dates, metrics, etc.)",
        inputSchema={
            "type": "object",
            "properties": {
                "slide_id": {
                    "type": "string",
                    "description": "Slide ID from the library index"
                }
            },
            "required": ["slide_id"]
        }
    ),
    Tool(
        name="list_library_stats",
        description="Get statistics about the slide library (total slides, categories, variants)",
        inputSchema={
            "type": "object",
            "properties": {}
        }
    ),
    Tool(
        name="batch_generate",
        description="Generate multiple slides from a list of specifications. Efficient batch processing.",
        inputSchema={
            "type": "object",
            "properties": {
                "slides": {
                    "type": "array",
                    "description": "Array of slide specifications",
                    "items": {
                        "type": "object",
                        "properties": {
                            "topic": {"type": "string"},
                            "user_content": {"type": "object"},
                            "output_filename": {"type": "string"}
                        },
                        "required": ["topic", "user_content"]
                    }
                }
            },
            "required": ["slides"]
        }
    ),
    Tool(
        name="preview_slide",
        description="Get metadata and preview information for a generated slide",
        inputSchema={
            "type": "object",
            "properties": {
                "filename": {
                    "type": "string",
                    "description": "Filename of the generated slide (e.g., 'my_slide.pptx')"
                }
            },
            "required": ["filename"]
        }
    ),
    Tool(
        name="compare_slides",
        description="Compare a generated slide to its source slide from library",
        inputSchema={
            "type": "object",
            "properties": {
                "generated_filename": {
                    "type": "string",
                    "description": "Filename of the generated slide"
                },
                "source_slide_id": {
                    "type": "string",
                    "description": "ID of the source slide from library"
                }
            },
            "required": ["generated_filename", "source_slide_id"]
        }
    )
]

# ============================================================================
# KNOWLEDGE GRAPH TOOLS
# ============================================================================

async def handle_kg_semantic_search(args: Dict) -> Dict:
    """KG semantic search for slides."""
    if not KG_AVAILABLE:
        return {"success": False, "error": "Knowledge Graph not available"}

    query = args["query"]
    limit = args.get("limit", 50)
    include_context = args.get("include_context", True)

    result = kg_tools.kg_semantic_search(
        query=query,
        limit=limit,
        include_context=include_context
    )

    return result


async def handle_kg_recommend_by_topics(args: Dict) -> Dict:
    """KG multi-factor recommendation."""
    if not KG_AVAILABLE:
        return {"success": False, "error": "Knowledge Graph not available"}

    topics = args["topics"]
    categories = args.get("categories", [])
    variables = args.get("variables", [])
    limit = args.get("limit", 50)

    result = kg_tools.kg_recommend_by_topics(
        topics=topics,
        categories=categories,
        variables=variables,
        limit=limit
    )

    return result


async def handle_kg_find_similar_slides(args: Dict) -> Dict:
    """Find slides similar to a given slide."""
    if not KG_AVAILABLE:
        return {"success": False, "error": "Knowledge Graph not available"}

    slide_path = args["slide_path"]
    limit = args.get("limit", 20)

    result = kg_tools.kg_find_similar_slides(
        slide_path=slide_path,
        limit=limit
    )

    return result


async def handle_kg_get_taxonomy_summary(args: Dict) -> Dict:
    """Get KG taxonomy summary."""
    if not KG_AVAILABLE:
        return {"success": False, "error": "Knowledge Graph not available"}

    result = kg_tools.kg_get_taxonomy_summary()
    return result


async def handle_kg_get_slide_context(args: Dict) -> Dict:
    """Get complete KG context for a slide."""
    if not KG_AVAILABLE:
        return {"success": False, "error": "Knowledge Graph not available"}

    slide_path = args["slide_path"]

    result = kg_tools.kg_get_slide_context(slide_path=slide_path)
    return result


async def handle_kg_get_diverse_recommendations(args: Dict) -> Dict:
    """Get diverse KG recommendations."""
    if not KG_AVAILABLE:
        return {"success": False, "error": "Knowledge Graph not available"}

    topics = args["topics"]
    limit = args.get("limit", 20)
    diversity_factor = args.get("diversity_factor", 0.3)

    result = kg_tools.kg_get_diverse_recommendations(
        topics=topics,
        limit=limit,
        diversity_factor=diversity_factor
    )

    return result


async def handle_kg_explain_recommendation(args: Dict) -> Dict:
    """Explain why a slide was recommended."""
    if not KG_AVAILABLE:
        return {"success": False, "error": "Knowledge Graph not available"}

    slide_id = args["slide_id"]
    query_topics = args["query_topics"]
    query_categories = args.get("query_categories", [])
    query_variables = args.get("query_variables", [])

    result = kg_tools.kg_explain_recommendation(
        slide_id=slide_id,
        query_topics=query_topics,
        query_categories=query_categories,
        query_variables=query_variables
    )

    return result


KG_TOOLS = [
    Tool(
        name="kg_semantic_search",
        description="Semantic search using Knowledge Graph. Returns up to 50 slides with full context (topics, categories, variables). Workflow: parse query → find matching KG nodes → get connected slides → add relationship context.",
        inputSchema={
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Search query (e.g., 'customer service quality assurance')"
                },
                "limit": {
                    "type": "integer",
                    "description": "Max slides to return (default: 50)",
                    "default": 50
                },
                "include_context": {
                    "type": "boolean",
                    "description": "Include relationship context (topics, categories, variables)",
                    "default": True
                }
            },
            "required": ["query"]
        }
    ),
    Tool(
        name="kg_recommend_by_topics",
        description="Multi-factor KG recommendation by topics, categories, and variables. Scoring: Topic 40%, Category 25%, Variable 20%, Similarity 15%. Returns ranked slides with composite scores and full context.",
        inputSchema={
            "type": "object",
            "properties": {
                "topics": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "List of topic names (required)"
                },
                "categories": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Optional category names"
                },
                "variables": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Optional variable names"
                },
                "limit": {
                    "type": "integer",
                    "description": "Max slides to return (default: 50)",
                    "default": 50
                }
            },
            "required": ["topics"]
        }
    ),
    Tool(
        name="kg_find_similar_slides",
        description="Find slides similar to a given slide using KG relationships. Returns similar slides ranked by composite score.",
        inputSchema={
            "type": "object",
            "properties": {
                "slide_path": {
                    "type": "string",
                    "description": "Source slide file path"
                },
                "limit": {
                    "type": "integer",
                    "description": "Max similar slides to return (default: 20)",
                    "default": 20
                }
            },
            "required": ["slide_path"]
        }
    ),
    Tool(
        name="kg_get_taxonomy_summary",
        description="Get KG taxonomy summary with node counts by type (topics, categories, variables, slides) and top topics/categories.",
        inputSchema={
            "type": "object",
            "properties": {}
        }
    ),
    Tool(
        name="kg_get_slide_context",
        description="Get complete KG context for a specific slide including all taxonomy connections and relationship strengths.",
        inputSchema={
            "type": "object",
            "properties": {
                "slide_path": {
                    "type": "string",
                    "description": "Slide file path"
                }
            },
            "required": ["slide_path"]
        }
    ),
    Tool(
        name="kg_get_diverse_recommendations",
        description="Get diverse slide recommendations avoiding redundancy. Uses diversity factor to balance relevance vs uniqueness.",
        inputSchema={
            "type": "object",
            "properties": {
                "topics": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "List of topic names"
                },
                "limit": {
                    "type": "integer",
                    "description": "Max slides to return (default: 20)",
                    "default": 20
                },
                "diversity_factor": {
                    "type": "number",
                    "description": "0-1, higher = more diverse (default: 0.3)",
                    "default": 0.3
                }
            },
            "required": ["topics"]
        }
    ),
    Tool(
        name="kg_explain_recommendation",
        description="Explain why a slide was recommended given query context (topics, categories, variables). Shows detailed scoring breakdown.",
        inputSchema={
            "type": "object",
            "properties": {
                "slide_id": {
                    "type": "string",
                    "description": "Slide ID from KG"
                },
                "query_topics": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Topics used in query"
                },
                "query_categories": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Categories used in query (optional)"
                },
                "query_variables": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Variables used in query (optional)"
                }
            },
            "required": ["slide_id", "query_topics"]
        }
    )
]

# ============================================================================
# COMBINE ALL TOOLS
# ============================================================================

ALL_TOOLS = ORIGINAL_TOOLS + AGENTIC_TOOLS + SLIDE_TOOLS + KG_TOOLS

# ============================================================================
# UNIFIED TOOL HANDLER
# ============================================================================

async def handle_tool_call(name: str, arguments: dict[str, Any]) -> str:
    """Handle MCP tool calls - original + agentic + slides."""
    try:
        # Agentic AI Tools
        if name == "ai_classify_document":
            return await ai_classify_document(
                arguments["file_path"],
                arguments.get("use_fast", True)
            )
        elif name == "ai_analyze_with_database":
            return await ai_analyze_with_database(arguments["file_path"])
        elif name == "ai_batch_classify":
            return await ai_batch_classify(
                arguments["directory"],
                arguments.get("max_concurrent", 5)
            )
        elif name == "ai_intelligent_routing":
            return await ai_intelligent_routing(arguments["file_path"])
        elif name == "ai_crewai_orchestration":
            return await ai_crewai_orchestration(arguments["file_path"])
        elif name == "ai_database_search":
            return await ai_database_search(arguments["category"])
        elif name == "ai_get_all_solutions":
            return await ai_get_all_solutions(arguments.get("limit", 100))

        # Slide Generation Tools
        elif name == "generate_slide":
            result = await handle_generate_slide(arguments)
            return json.dumps(result, indent=2)
        elif name == "search_library":
            result = await handle_search_library(arguments)
            return json.dumps(result, indent=2)
        elif name == "detect_variables":
            result = await handle_detect_variables(arguments)
            return json.dumps(result, indent=2)
        elif name == "list_library_stats":
            result = await handle_library_stats(arguments)
            return json.dumps(result, indent=2)
        elif name == "batch_generate":
            result = await handle_batch_generate(arguments)
            return json.dumps(result, indent=2)
        elif name == "preview_slide":
            result = await handle_preview_slide(arguments)
            return json.dumps(result, indent=2)
        elif name == "compare_slides":
            result = await handle_compare_slides(arguments)
            return json.dumps(result, indent=2)

        # Knowledge Graph Tools
        elif name == "kg_semantic_search":
            result = await handle_kg_semantic_search(arguments)
            return json.dumps(result, indent=2)
        elif name == "kg_recommend_by_topics":
            result = await handle_kg_recommend_by_topics(arguments)
            return json.dumps(result, indent=2)
        elif name == "kg_find_similar_slides":
            result = await handle_kg_find_similar_slides(arguments)
            return json.dumps(result, indent=2)
        elif name == "kg_get_taxonomy_summary":
            result = await handle_kg_get_taxonomy_summary(arguments)
            return json.dumps(result, indent=2)
        elif name == "kg_get_slide_context":
            result = await handle_kg_get_slide_context(arguments)
            return json.dumps(result, indent=2)
        elif name == "kg_get_diverse_recommendations":
            result = await handle_kg_get_diverse_recommendations(arguments)
            return json.dumps(result, indent=2)
        elif name == "kg_explain_recommendation":
            result = await handle_kg_explain_recommendation(arguments)
            return json.dumps(result, indent=2)

        # Original Document Manipulation Tools
        # PDF Tools
        elif name == "pdf_extract_text":
            return pdf_extract_text(
                arguments["file_path"], arguments.get("layout", False)
            )
        elif name == "pdf_extract_tables":
            return pdf_extract_tables(arguments["file_path"])
        elif name == "pdf_merge":
            return pdf_merge(arguments["file_paths"], arguments["output_path"])
        elif name == "pdf_split":
            return pdf_split(
                arguments["file_path"], arguments["output_dir"], arguments.get("pages")
            )
        elif name == "pdf_metadata":
            return pdf_metadata(arguments["file_path"])

        # XLSX Tools
        elif name == "xlsx_read":
            return xlsx_read(arguments["file_path"], arguments.get("sheet_name"))
        elif name == "xlsx_analyze":
            return xlsx_analyze(arguments["file_path"], arguments.get("sheet_name"))
        elif name == "xlsx_write":
            return xlsx_write(arguments["data"], arguments["output_path"])
        elif name == "xlsx_to_csv":
            return xlsx_to_csv(arguments["file_path"], arguments["output_dir"])

        # DOCX Tools
        elif name == "docx_extract_text":
            return docx_extract_text(arguments["file_path"])
        elif name == "docx_to_markdown":
            return docx_to_markdown(
                arguments["file_path"], arguments.get("track_changes", "all")
            )
        elif name == "docx_metadata":
            return docx_metadata(arguments["file_path"])
        elif name == "docx_unpack":
            return docx_unpack(arguments["file_path"], arguments["output_dir"])
        elif name == "docx_pack":
            return docx_pack(arguments["input_dir"], arguments["output_path"])

        # PPTX Tools
        elif name == "pptx_extract_text":
            return pptx_extract_text(arguments["file_path"])
        elif name == "pptx_to_markdown":
            return pptx_to_markdown(arguments["file_path"])
        elif name == "pptx_thumbnails":
            return pptx_thumbnails(
                arguments["file_path"],
                arguments["output_dir"],
                arguments.get("cols", 5),
            )
        elif name == "pptx_inventory":
            return pptx_inventory(arguments["file_path"], arguments["output_path"])
        elif name == "pptx_replace":
            return pptx_replace(
                arguments["file_path"],
                arguments["replacements_json"],
                arguments["output_path"],
            )
        elif name == "pptx_metadata":
            return pptx_metadata(arguments["file_path"])
        elif name == "pptx_unpack":
            return pptx_unpack(arguments["file_path"], arguments["output_dir"])
        elif name == "pptx_pack":
            return pptx_pack(arguments["input_dir"], arguments["output_path"])

        else:
            return f"Unknown tool: {name}"

    except Exception as e:
        logger.exception(f"Error handling tool {name}")
        return f"Error: {e!s}"


# ============================================================================
# MCP SERVER
# ============================================================================

mcp_server = Server("foundever-unified")


@mcp_server.list_tools()
async def list_tools() -> list[Tool]:
    """List all available tools - documents + agentic + slides."""
    return ALL_TOOLS


@mcp_server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    """Handle tool calls."""
    result = await handle_tool_call(name, arguments or {})
    return [TextContent(type="text", text=result)]


def create_sse_app():
    """Create Starlette app with SSE transport."""
    sse_transport = SseServerTransport("/mcp/messages")

    async def handle_sse_get(request):
        async with sse_transport.connect_sse(
            request.scope, request.receive, request._send
        ) as streams:
            await mcp_server.run(
                streams[0], streams[1], mcp_server.create_initialization_options()
            )

    async def handle_sse_post(request):
        await sse_transport.handle_post_message(
            request.scope, request.receive, request._send
        )

    async def handle_health(request):
        """Unified health check showing all system statuses."""
        slide_count = 0
        if SLIDES_AVAILABLE and generator:
            slide_count = len(generator.indexer.index_data.get('slides', []))

        kg_nodes = 0
        kg_slide_count = 0
        if KG_AVAILABLE and kg_tools:
            kg_nodes = len(kg_tools.kg_loader.nodes)
            kg_slide_count = len(kg_tools.kg_loader.get_nodes_by_type('slide'))

        health_data = {
            "status": "ok",
            "service": "foundever-mcp",
            "version": "3.0.0",
            "tools": {
                "total": len(ALL_TOOLS),
                "documents": len(ORIGINAL_TOOLS),
                "ai_analysis": len(AGENTIC_TOOLS),
                "slides": len(SLIDE_TOOLS),
                "knowledge_graph": len(KG_TOOLS)
            },
            "features": {
                "documents": {
                    "available": True,
                    "pdf": 5,
                    "xlsx": 4,
                    "docx": 5,
                    "pptx": 8
                },
                "agentic_ai": {
                    "available": AGENTS_AVAILABLE,
                    "fast_model": "qwen2.5:7b" if AGENTS_AVAILABLE else None,
                    "complex_model": "gpt-oss:120b-analytics" if AGENTS_AVAILABLE else None,
                    "database_solutions": 2506 if AGENTS_AVAILABLE else 0,
                    "throughput": "17,000 docs/hour" if AGENTS_AVAILABLE else None,
                    "crewai_orchestration": CREWAI_AVAILABLE
                },
                "slides": {
                    "available": SLIDES_AVAILABLE,
                    "library_slides": slide_count,
                    "ai_enhanced": bool(generator.mapper) if SLIDES_AVAILABLE else False,
                    "ai_model": "Claude 3.5 Sonnet" if (SLIDES_AVAILABLE and generator.mapper) else None
                },
                "knowledge_graph": {
                    "available": KG_AVAILABLE,
                    "total_nodes": kg_nodes,
                    "slides": kg_slide_count,
                    "topics": len(kg_tools.kg_loader.get_nodes_by_type('topic')) if KG_AVAILABLE else 0,
                    "categories": len(kg_tools.kg_loader.get_nodes_by_type('category')) if KG_AVAILABLE else 0,
                    "variables": len(kg_tools.kg_loader.get_nodes_by_type('variable')) if KG_AVAILABLE else 0
                }
            }
        }

        return JSONResponse(health_data)

    async def handle_info(request):
        """Detailed server information."""
        slide_count = 0
        if SLIDES_AVAILABLE and generator:
            slide_count = len(generator.indexer.index_data.get('slides', []))

        return JSONResponse({
            "name": "Foundever MCP Server - Unified Edition",
            "version": "3.0.0",
            "description": "Production MCP server with document processing, agentic AI, and slide generation",
            "capabilities": {
                "document_processing": {
                    "enabled": True,
                    "formats": ["PDF", "XLSX", "DOCX", "PPTX"],
                    "tools": len(ORIGINAL_TOOLS)
                },
                "agentic_ai": {
                    "enabled": AGENTS_AVAILABLE,
                    "models": ["qwen2.5:7b", "gpt-oss:120b-analytics"] if AGENTS_AVAILABLE else [],
                    "database": "PostgreSQL (2,506 solutions)" if AGENTS_AVAILABLE else None,
                    "tools": len(AGENTIC_TOOLS)
                },
                "slide_generation": {
                    "enabled": SLIDES_AVAILABLE,
                    "library_slides": slide_count,
                    "ai_enhanced": bool(generator.mapper) if SLIDES_AVAILABLE else False,
                    "tools": len(SLIDE_TOOLS)
                }
            },
            "total_tools": len(ALL_TOOLS),
            "tools": [t.name for t in ALL_TOOLS],
            "mcp_endpoint": "/mcp/messages",
            "endpoints": {
                "health": "/health",
                "info": "/",
                "slides": "/slides/<filename>"
            }
        })

    async def handle_download_slide(request):
        """Download a generated slide."""
        filename = request.path_params["filename"]
        filepath = OUTPUT_DIR / filename

        if not filepath.exists():
            return JSONResponse({"error": "Slide not found"}, status_code=404)

        return FileResponse(
            filepath,
            media_type="application/vnd.openxmlformats-officedocument.presentationml.presentation",
            filename=filename
        )

    routes = [
        Route("/mcp/messages", endpoint=handle_sse_get, methods=["GET"]),
        Route("/mcp/messages", endpoint=handle_sse_post, methods=["POST"]),
        Route("/health", endpoint=handle_health),
        Route("/", endpoint=handle_info),
        Route("/slides/{filename}", endpoint=handle_download_slide),
    ]

    return Starlette(routes=routes)


def run_http(host: str = "0.0.0.0", port: int = 8420):  # noqa: S104
    """Run unified Foundever MCP server over HTTP/SSE."""
    app = create_sse_app()

    logger.info("=" * 80)
    logger.info("Foundever MCP Server - Unified Edition v3.0.0")
    logger.info("=" * 80)
    logger.info(f"Server starting on http://{host}:{port}")
    logger.info(f"MCP endpoint: http://{host}:{port}/mcp/messages")
    logger.info(f"Health check: http://{host}:{port}/health")
    logger.info(f"Server info: http://{host}:{port}/")
    logger.info("-" * 80)
    logger.info(f"Total tools: {len(ALL_TOOLS)}")
    logger.info(f"  - Document processing: {len(ORIGINAL_TOOLS)} tools")
    logger.info(f"  - Agentic AI: {len(AGENTIC_TOOLS)} tools {'✅ ACTIVE' if AGENTS_AVAILABLE else '⚠️  DISABLED'}")
    logger.info(f"  - Slide generation: {len(SLIDE_TOOLS)} tools {'✅ ACTIVE' if SLIDES_AVAILABLE else '⚠️  DISABLED'}")
    logger.info(f"  - Knowledge Graph: {len(KG_TOOLS)} tools {'✅ ACTIVE' if KG_AVAILABLE else '⚠️  DISABLED'}")
    logger.info("-" * 80)

    if AGENTS_AVAILABLE:
        logger.info("✅ Agentic AI Features:")
        logger.info("   - Fast model: qwen2.5:7b")
        logger.info("   - Complex model: gpt-oss:120b-analytics")
        logger.info("   - Database: 2,506 Foundever solutions")
        logger.info("   - Throughput: 17,000 docs/hour")
        if CREWAI_AVAILABLE:
            logger.info("   - CrewAI orchestration: enabled")

    if SLIDES_AVAILABLE:
        slide_count = len(generator.indexer.index_data.get('slides', []))
        logger.info("✅ Slide Generation Features:")
        logger.info(f"   - Library slides: {slide_count}")
        logger.info(f"   - AI enhancement: {'enabled (Claude 3.5 Sonnet)' if generator.mapper else 'code-only mode'}")
        logger.info(f"   - Output directory: {OUTPUT_DIR}")

    if KG_AVAILABLE:
        logger.info("✅ Knowledge Graph Features:")
        logger.info(f"   - Total nodes: {len(kg_tools.kg_loader.nodes)}")
        logger.info(f"   - Topics: {len(kg_tools.kg_loader.get_nodes_by_type('topic'))}")
        logger.info(f"   - Categories: {len(kg_tools.kg_loader.get_nodes_by_type('category'))}")
        logger.info(f"   - Variables: {len(kg_tools.kg_loader.get_nodes_by_type('variable'))}")
        logger.info(f"   - Slides: {len(kg_tools.kg_loader.get_nodes_by_type('slide'))}")
        logger.info(f"   - Semantic search with context")

    logger.info("=" * 80)

    uvicorn.run(app, host=host, port=port, log_level="info")


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8420
    run_http(port=port)
