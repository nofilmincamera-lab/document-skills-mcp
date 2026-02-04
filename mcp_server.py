#!/usr/bin/env python3
"""
Document Skills MCP Server
==========================
Model Context Protocol server exposing document manipulation tools.
Based on Composio's awesome-claude-skills document-skills.

Endpoint: http://localhost:8421/mcp
"""

import json
import logging
import os
from pathlib import Path
from typing import Any

import uvicorn
from mcp.server import Server
from mcp.server.sse import SseServerTransport
from mcp.types import TextContent, Tool
from starlette.applications import Starlette
from starlette.responses import JSONResponse
from starlette.routing import Route

from security import (
    SecurityError,
    safe_subprocess_run,
    sanitize_error_message,
    validate_cols,
    validate_page_ranges,
    validate_path,
    validate_track_changes,
)


# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("mcp-document-skills")

BASE_DIR = Path(__file__).parent

# Debug mode - set to False in production
DEBUG_MODE = os.environ.get("DEBUG_MODE", "false").lower() == "true"

# ============================================================================
# PDF TOOLS
# ============================================================================


def pdf_extract_text(file_path: str, layout: bool = False) -> str:
    """Extract text from PDF using pdfplumber or pdftotext."""
    try:
        # Validate and sanitize file path
        safe_path = validate_path(
            file_path, must_exist=True, allowed_extensions=[".pdf"]
        )

        try:
            import pdfplumber

            text_parts = []
            with pdfplumber.open(str(safe_path)) as pdf:
                for i, page in enumerate(pdf.pages, 1):
                    text = page.extract_text()
                    if text:
                        text_parts.append(f"--- PAGE {i} ---\n{text}")
            return "\n\n".join(text_parts) if text_parts else "No text found in PDF"
        except ImportError:
            # Fallback to pdftotext command
            cmd = ["pdftotext"]
            if layout:
                cmd.append("-layout")
            cmd.extend([str(safe_path), "-"])
            result = safe_subprocess_run(cmd, timeout=60)
            return (
                result.stdout if result.returncode == 0 else f"Error: {result.stderr}"
            )
    except SecurityError as e:
        return sanitize_error_message(e, DEBUG_MODE)
    except Exception as e:
        logger.exception(f"Error extracting PDF text from {file_path}")
        return sanitize_error_message(e, DEBUG_MODE)


def pdf_extract_tables(file_path: str) -> str:
    """Extract tables from PDF using pdfplumber."""
    try:
        safe_path = validate_path(
            file_path, must_exist=True, allowed_extensions=[".pdf"]
        )

        try:
            import pdfplumber

            output = []
            with pdfplumber.open(str(safe_path)) as pdf:
                for i, page in enumerate(pdf.pages, 1):
                    tables = page.extract_tables()
                    if tables:
                        output.append(f"## Page {i}")
                        for j, table in enumerate(tables, 1):
                            output.append(f"### Table {j}")
                            for row in table:
                                output.append(
                                    " | ".join(
                                        str(cell) if cell else "" for cell in row
                                    )
                                )
                            output.append("")
            return "\n".join(output) if output else "No tables found in PDF"
        except ImportError:
            return "Error: pdfplumber not installed. Run: pip install pdfplumber"
    except SecurityError as e:
        return sanitize_error_message(e, DEBUG_MODE)
    except Exception as e:
        logger.exception(f"Error extracting tables from {file_path}")
        return sanitize_error_message(e, DEBUG_MODE)


def pdf_merge(file_paths: list[str], output_path: str) -> str:
    """Merge multiple PDFs into one."""
    try:
        # Validate output path
        safe_output = validate_path(output_path, allowed_extensions=[".pdf"])

        # Validate all input paths
        safe_inputs = []
        for pdf_file in file_paths:
            safe_inputs.append(
                validate_path(pdf_file, must_exist=True, allowed_extensions=[".pdf"])
            )

        try:
            from pypdf import PdfReader, PdfWriter

            writer = PdfWriter()
            for pdf_file in safe_inputs:
                reader = PdfReader(str(pdf_file))
                for page in reader.pages:
                    writer.add_page(page)
            with safe_output.open("wb") as f:
                writer.write(f)
            return f"Merged {len(file_paths)} PDFs into {output_path}"
        except ImportError:
            return "Error: pypdf not installed. Run: pip install pypdf"
    except SecurityError as e:
        return sanitize_error_message(e, DEBUG_MODE)
    except Exception as e:
        logger.exception("Error merging PDFs")
        return sanitize_error_message(e, DEBUG_MODE)


def pdf_split(file_path: str, output_dir: str, pages: str | None = None) -> str:
    """Split PDF into individual pages or ranges."""
    try:
        # Validate input path
        safe_input = validate_path(
            file_path, must_exist=True, allowed_extensions=[".pdf"]
        )

        # Validate output directory
        safe_output_dir = validate_path(output_dir)
        safe_output_dir.mkdir(parents=True, exist_ok=True)

        try:
            from pypdf import PdfReader, PdfWriter

            reader = PdfReader(str(safe_input))

            if pages:
                # Use secure page range parser
                page_nums = validate_page_ranges(pages)
            else:
                page_nums = list(range(len(reader.pages)))

            # Validate requested pages exist
            if page_nums and max(page_nums) >= len(reader.pages):
                return f"Error: Requested pages exceed PDF page count ({len(reader.pages)})"

            output_files = []
            for i in page_nums:
                writer = PdfWriter()
                writer.add_page(reader.pages[i])
                out_path = safe_output_dir / f"page_{i + 1}.pdf"
                with out_path.open("wb") as f:
                    writer.write(f)
                output_files.append(str(out_path))

            return f"Split into {len(output_files)} files in {output_dir}"
        except ImportError:
            return "Error: pypdf not installed. Run: pip install pypdf"
    except SecurityError as e:
        return sanitize_error_message(e, DEBUG_MODE)
    except Exception as e:
        logger.exception(f"Error splitting PDF {file_path}")
        return sanitize_error_message(e, DEBUG_MODE)


def pdf_metadata(file_path: str) -> str:
    """Extract PDF metadata."""
    try:
        safe_path = validate_path(
            file_path, must_exist=True, allowed_extensions=[".pdf"]
        )

        try:
            from pypdf import PdfReader

            reader = PdfReader(str(safe_path))
            meta = reader.metadata
            info = {
                "Pages": len(reader.pages),
                "Title": meta.title if meta else None,
                "Author": meta.author if meta else None,
                "Subject": meta.subject if meta else None,
                "Creator": meta.creator if meta else None,
            }
            return json.dumps({k: v for k, v in info.items() if v}, indent=2)
        except ImportError:
            return "Error: pypdf not installed"
    except SecurityError as e:
        return sanitize_error_message(e, DEBUG_MODE)
    except Exception as e:
        logger.exception(f"Error extracting PDF metadata from {file_path}")
        return sanitize_error_message(e, DEBUG_MODE)


# ============================================================================
# XLSX TOOLS
# ============================================================================


def xlsx_read(file_path: str, sheet_name: str | None = None) -> str:
    """Read Excel file and return as JSON."""
    try:
        safe_path = validate_path(
            file_path, must_exist=True, allowed_extensions=[".xlsx", ".xls"]
        )

        try:
            import pandas as pd

            if sheet_name:
                df = pd.read_excel(str(safe_path), sheet_name=sheet_name)
                return df.to_json(orient="records", indent=2)
            else:
                # Read all sheets
                all_sheets = pd.read_excel(str(safe_path), sheet_name=None)
                result = {}
                for name, df in all_sheets.items():
                    result[name] = json.loads(df.to_json(orient="records"))
                return json.dumps(result, indent=2)
        except ImportError:
            return "Error: pandas not installed. Run: pip install pandas openpyxl"
    except SecurityError as e:
        return sanitize_error_message(e, DEBUG_MODE)
    except Exception as e:
        logger.exception(f"Error reading Excel file {file_path}")
        return sanitize_error_message(e, DEBUG_MODE)


def xlsx_analyze(file_path: str, sheet_name: str | None = None) -> str:
    """Analyze Excel file - return statistics and structure."""
    try:
        safe_path = validate_path(
            file_path, must_exist=True, allowed_extensions=[".xlsx", ".xls"]
        )

        try:
            import pandas as pd

            if sheet_name:
                df = pd.read_excel(str(safe_path), sheet_name=sheet_name)
                sheets = {sheet_name: df}
            else:
                sheets = pd.read_excel(str(safe_path), sheet_name=None)

            output = []
            for name, df in sheets.items():
                output.append(f"## Sheet: {name}")
                output.append(f"- Rows: {len(df)}")
                output.append(f"- Columns: {len(df.columns)}")
                output.append(f"- Column names: {list(df.columns)}")
                output.append(f"- Data types:\n{df.dtypes.to_string()}")
                output.append(f"- Statistics:\n{df.describe().to_string()}")
                output.append("")

            return "\n".join(output)
        except ImportError:
            return "Error: pandas not installed"
    except SecurityError as e:
        return sanitize_error_message(e, DEBUG_MODE)
    except Exception as e:
        logger.exception(f"Error analyzing Excel file {file_path}")
        return sanitize_error_message(e, DEBUG_MODE)


def xlsx_write(data: dict, output_path: str) -> str:
    """Write data to Excel file."""
    try:
        safe_output = validate_path(output_path, allowed_extensions=[".xlsx", ".xls"])

        try:
            import pandas as pd

            with pd.ExcelWriter(str(safe_output), engine="openpyxl") as writer:
                for sheet_name, records in data.items():
                    df = pd.DataFrame(records)
                    df.to_excel(writer, sheet_name=sheet_name, index=False)

            return f"Written to {output_path}"
        except ImportError:
            return "Error: pandas/openpyxl not installed"
    except SecurityError as e:
        return sanitize_error_message(e, DEBUG_MODE)
    except Exception as e:
        logger.exception(f"Error writing Excel file to {output_path}")
        return sanitize_error_message(e, DEBUG_MODE)


def xlsx_to_csv(file_path: str, output_dir: str) -> str:
    """Convert Excel sheets to CSV files."""
    try:
        safe_input = validate_path(
            file_path, must_exist=True, allowed_extensions=[".xlsx", ".xls"]
        )
        safe_output_dir = validate_path(output_dir)
        safe_output_dir.mkdir(parents=True, exist_ok=True)

        try:
            import pandas as pd

            sheets = pd.read_excel(str(safe_input), sheet_name=None)
            output_files = []
            for name, df in sheets.items():
                # Sanitize sheet name for filename
                safe_name = "".join(
                    c if c.isalnum() or c in "_- " else "_" for c in name
                )
                safe_name = safe_name.replace(" ", "_")
                out_path = safe_output_dir / f"{safe_name}.csv"
                df.to_csv(str(out_path), index=False)
                output_files.append(str(out_path))
            return f"Converted {len(output_files)} sheets to CSV in {output_dir}"
        except ImportError:
            return "Error: pandas not installed"
    except SecurityError as e:
        return sanitize_error_message(e, DEBUG_MODE)
    except Exception as e:
        logger.exception("Error converting Excel to CSV")
        return sanitize_error_message(e, DEBUG_MODE)


# ============================================================================
# DOCX TOOLS
# ============================================================================


def docx_extract_text(file_path: str) -> str:
    """Extract text from Word document."""
    try:
        safe_path = validate_path(
            file_path, must_exist=True, allowed_extensions=[".docx", ".doc"]
        )

        try:
            from docx import Document

            doc = Document(str(safe_path))
            text_parts = []

            for para in doc.paragraphs:
                if para.text.strip():
                    text_parts.append(para.text)

            for table in doc.tables:
                for row in table.rows:
                    row_text = " | ".join(
                        cell.text for cell in row.cells if cell.text.strip()
                    )
                    if row_text:
                        text_parts.append(f"[TABLE] {row_text}")

            return "\n".join(text_parts)
        except ImportError:
            return "Error: python-docx not installed. Run: pip install python-docx"
    except SecurityError as e:
        return sanitize_error_message(e, DEBUG_MODE)
    except Exception as e:
        logger.exception(f"Error extracting text from DOCX {file_path}")
        return sanitize_error_message(e, DEBUG_MODE)


def docx_to_markdown(file_path: str, track_changes: str = "all") -> str:
    """Convert Word document to markdown using pandoc."""
    try:
        safe_path = validate_path(
            file_path, must_exist=True, allowed_extensions=[".docx", ".doc"]
        )
        validated_track_changes = validate_track_changes(track_changes)

        cmd = [
            "pandoc",
            f"--track-changes={validated_track_changes}",
            str(safe_path),
            "-t",
            "markdown",
        ]
        result = safe_subprocess_run(cmd, timeout=60)
        if result.returncode == 0:
            return result.stdout
        return "Error: Pandoc conversion failed"
    except SecurityError as e:
        return sanitize_error_message(e, DEBUG_MODE)
    except Exception as e:
        logger.exception("Error converting DOCX to markdown")
        return sanitize_error_message(e, DEBUG_MODE)


def docx_metadata(file_path: str) -> str:
    """Extract Word document metadata."""
    try:
        safe_path = validate_path(
            file_path, must_exist=True, allowed_extensions=[".docx", ".doc"]
        )

        try:
            from docx import Document

            doc = Document(str(safe_path))
            props = doc.core_properties
            info = {
                "Title": props.title,
                "Author": props.author,
                "Subject": props.subject,
                "Keywords": props.keywords,
                "Created": str(props.created) if props.created else None,
                "Modified": str(props.modified) if props.modified else None,
                "Paragraphs": len(doc.paragraphs),
                "Tables": len(doc.tables),
            }
            return json.dumps({k: v for k, v in info.items() if v}, indent=2)
        except ImportError:
            return "Error: python-docx not installed"
    except SecurityError as e:
        return sanitize_error_message(e, DEBUG_MODE)
    except Exception as e:
        logger.exception("Error extracting DOCX metadata")
        return sanitize_error_message(e, DEBUG_MODE)


def docx_unpack(file_path: str, output_dir: str) -> str:
    """Unpack DOCX to raw XML files."""
    try:
        safe_input = validate_path(
            file_path, must_exist=True, allowed_extensions=[".docx"]
        )
        safe_output_dir = validate_path(output_dir)

        script = BASE_DIR / "docx" / "ooxml" / "scripts" / "unpack.py"
        if not script.exists():
            return "Error: unpack.py not found"

        result = safe_subprocess_run(
            ["python3", str(script), str(safe_input), str(safe_output_dir)], timeout=60
        )
        if result.returncode == 0:
            return f"Unpacked to {output_dir}\n{result.stdout}"
        return "Error: Unpack operation failed"
    except SecurityError as e:
        return sanitize_error_message(e, DEBUG_MODE)
    except Exception as e:
        logger.exception("Error unpacking DOCX")
        return sanitize_error_message(e, DEBUG_MODE)


def docx_pack(input_dir: str, output_path: str) -> str:
    """Pack XML files back into DOCX."""
    try:
        safe_input_dir = validate_path(input_dir, must_exist=True)
        safe_output = validate_path(output_path, allowed_extensions=[".docx"])

        script = BASE_DIR / "docx" / "ooxml" / "scripts" / "pack.py"
        if not script.exists():
            return "Error: pack.py not found"

        result = safe_subprocess_run(
            ["python3", str(script), str(safe_input_dir), str(safe_output)], timeout=60
        )
        if result.returncode == 0:
            return f"Packed to {output_path}\n{result.stdout}"
        return "Error: Pack operation failed"
    except SecurityError as e:
        return sanitize_error_message(e, DEBUG_MODE)
    except Exception as e:
        logger.exception("Error packing DOCX")
        return sanitize_error_message(e, DEBUG_MODE)


# ============================================================================
# PPTX TOOLS
# ============================================================================


def pptx_extract_text(file_path: str) -> str:
    """Extract text from PowerPoint using python-pptx."""
    try:
        safe_path = validate_path(
            file_path, must_exist=True, allowed_extensions=[".pptx", ".ppt"]
        )

        try:
            from pptx import Presentation

            prs = Presentation(str(safe_path))
            output = []

            for i, slide in enumerate(prs.slides, 1):
                output.append(f"--- SLIDE {i} ---")
                texts = []
                for shape in slide.shapes:
                    if hasattr(shape, "text") and shape.text.strip():
                        texts.append(shape.text)
                    if shape.has_table:
                        for row in shape.table.rows:
                            row_text = " | ".join(
                                cell.text for cell in row.cells if cell.text
                            )
                            if row_text:
                                texts.append(f"[TABLE] {row_text}")
                output.append("\n".join(texts))
                output.append("")

            return "\n".join(output)
        except ImportError:
            return "Error: python-pptx not installed. Run: pip install python-pptx"
    except SecurityError as e:
        return sanitize_error_message(e, DEBUG_MODE)
    except Exception as e:
        logger.exception("Error extracting text from PPTX")
        return sanitize_error_message(e, DEBUG_MODE)


def pptx_to_markdown(file_path: str) -> str:
    """Convert PowerPoint to markdown using markitdown."""
    try:
        safe_path = validate_path(
            file_path, must_exist=True, allowed_extensions=[".pptx", ".ppt"]
        )

        result = safe_subprocess_run(
            ["python3", "-m", "markitdown", str(safe_path)], timeout=60
        )
        if result.returncode == 0:
            return result.stdout
        return "Error: Markitdown conversion failed"
    except SecurityError as e:
        return sanitize_error_message(e, DEBUG_MODE)
    except Exception as e:
        logger.exception("Error converting PPTX to markdown")
        return sanitize_error_message(e, DEBUG_MODE)


def pptx_thumbnails(file_path: str, output_dir: str, cols: int = 5) -> str:
    """Generate slide thumbnails."""
    try:
        safe_input = validate_path(
            file_path, must_exist=True, allowed_extensions=[".pptx", ".ppt"]
        )
        safe_output_dir = validate_path(output_dir)
        validated_cols = validate_cols(cols)

        script = BASE_DIR / "pptx" / "scripts" / "thumbnail.py"
        if not script.exists():
            return "Error: thumbnail.py not found"

        safe_output_dir.mkdir(parents=True, exist_ok=True)
        result = safe_subprocess_run(
            [
                "python3",
                str(script),
                str(safe_input),
                f"{safe_output_dir!s}/thumbnails",
                f"--cols={validated_cols}",
            ],
            timeout=120,
        )
        if result.returncode == 0:
            return f"Thumbnails generated in {output_dir}\n{result.stdout}"
        return "Error: Thumbnail generation failed"
    except SecurityError as e:
        return sanitize_error_message(e, DEBUG_MODE)
    except Exception as e:
        logger.exception("Error generating PPTX thumbnails")
        return sanitize_error_message(e, DEBUG_MODE)


def pptx_inventory(file_path: str, output_path: str) -> str:
    """Get text inventory from PowerPoint."""
    try:
        safe_input = validate_path(
            file_path, must_exist=True, allowed_extensions=[".pptx", ".ppt"]
        )
        safe_output = validate_path(output_path, allowed_extensions=[".json"])

        script = BASE_DIR / "pptx" / "scripts" / "inventory.py"
        if not script.exists():
            return "Error: inventory.py not found"

        result = safe_subprocess_run(
            ["python3", str(script), str(safe_input), str(safe_output)], timeout=60
        )
        if result.returncode == 0:
            return f"Inventory saved to {output_path}\n{result.stdout}"
        return "Error: Inventory generation failed"
    except SecurityError as e:
        return sanitize_error_message(e, DEBUG_MODE)
    except Exception as e:
        logger.exception("Error generating PPTX inventory")
        return sanitize_error_message(e, DEBUG_MODE)


def pptx_replace(file_path: str, replacements_json: str, output_path: str) -> str:
    """Replace text in PowerPoint slides."""
    try:
        safe_input = validate_path(
            file_path, must_exist=True, allowed_extensions=[".pptx", ".ppt"]
        )
        safe_replacements = validate_path(
            replacements_json, must_exist=True, allowed_extensions=[".json"]
        )
        safe_output = validate_path(output_path, allowed_extensions=[".pptx", ".ppt"])

        script = BASE_DIR / "pptx" / "scripts" / "replace.py"
        if not script.exists():
            return "Error: replace.py not found"

        result = safe_subprocess_run(
            [
                "python3",
                str(script),
                str(safe_input),
                str(safe_replacements),
                str(safe_output),
            ],
            timeout=120,
        )
        if result.returncode == 0:
            return f"Replaced text, saved to {output_path}\n{result.stdout}"
        return "Error: Text replacement failed"
    except SecurityError as e:
        return sanitize_error_message(e, DEBUG_MODE)
    except Exception as e:
        logger.exception("Error replacing text in PPTX")
        return sanitize_error_message(e, DEBUG_MODE)


def pptx_unpack(file_path: str, output_dir: str) -> str:
    """Unpack PPTX to raw XML files."""
    try:
        safe_input = validate_path(
            file_path, must_exist=True, allowed_extensions=[".pptx"]
        )
        safe_output_dir = validate_path(output_dir)

        script = BASE_DIR / "pptx" / "ooxml" / "scripts" / "unpack.py"
        if not script.exists():
            return "Error: unpack.py not found"

        result = safe_subprocess_run(
            ["python3", str(script), str(safe_input), str(safe_output_dir)], timeout=60
        )
        if result.returncode == 0:
            return f"Unpacked to {output_dir}\n{result.stdout}"
        return "Error: Unpack operation failed"
    except SecurityError as e:
        return sanitize_error_message(e, DEBUG_MODE)
    except Exception as e:
        logger.exception("Error unpacking PPTX")
        return sanitize_error_message(e, DEBUG_MODE)


def pptx_pack(input_dir: str, output_path: str) -> str:
    """Pack XML files back into PPTX."""
    try:
        safe_input_dir = validate_path(input_dir, must_exist=True)
        safe_output = validate_path(output_path, allowed_extensions=[".pptx"])

        script = BASE_DIR / "pptx" / "ooxml" / "scripts" / "pack.py"
        if not script.exists():
            return "Error: pack.py not found"

        result = safe_subprocess_run(
            ["python3", str(script), str(safe_input_dir), str(safe_output)], timeout=60
        )
        if result.returncode == 0:
            return f"Packed to {output_path}\n{result.stdout}"
        return "Error: Pack operation failed"
    except SecurityError as e:
        return sanitize_error_message(e, DEBUG_MODE)
    except Exception as e:
        logger.exception("Error packing PPTX")
        return sanitize_error_message(e, DEBUG_MODE)


def pptx_metadata(file_path: str) -> str:
    """Extract PowerPoint metadata."""
    try:
        safe_path = validate_path(
            file_path, must_exist=True, allowed_extensions=[".pptx", ".ppt"]
        )

        try:
            from pptx import Presentation

            prs = Presentation(str(safe_path))
            props = prs.core_properties
            info = {
                "Title": props.title,
                "Author": props.author,
                "Subject": props.subject,
                "Slides": len(prs.slides),
                "Created": str(props.created) if props.created else None,
                "Modified": str(props.modified) if props.modified else None,
            }
            return json.dumps({k: v for k, v in info.items() if v}, indent=2)
        except ImportError:
            return "Error: python-pptx not installed"
    except SecurityError as e:
        return sanitize_error_message(e, DEBUG_MODE)
    except Exception as e:
        logger.exception("Error extracting PPTX metadata")
        return sanitize_error_message(e, DEBUG_MODE)


# ============================================================================
# MCP TOOL DEFINITIONS
# ============================================================================

TOOLS = [
    # PDF Tools
    Tool(
        name="pdf_extract_text",
        description="Extract text content from a PDF file. Optionally preserve layout.",
        inputSchema={
            "type": "object",
            "properties": {
                "file_path": {"type": "string", "description": "Path to PDF file"},
                "layout": {
                    "type": "boolean",
                    "description": "Preserve layout (default: false)",
                    "default": False,
                },
            },
            "required": ["file_path"],
        },
    ),
    Tool(
        name="pdf_extract_tables",
        description="Extract tables from a PDF file as structured text.",
        inputSchema={
            "type": "object",
            "properties": {
                "file_path": {"type": "string", "description": "Path to PDF file"}
            },
            "required": ["file_path"],
        },
    ),
    Tool(
        name="pdf_merge",
        description="Merge multiple PDF files into one.",
        inputSchema={
            "type": "object",
            "properties": {
                "file_paths": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "List of PDF file paths to merge",
                },
                "output_path": {
                    "type": "string",
                    "description": "Output path for merged PDF",
                },
            },
            "required": ["file_paths", "output_path"],
        },
    ),
    Tool(
        name="pdf_split",
        description="Split a PDF into individual pages or page ranges.",
        inputSchema={
            "type": "object",
            "properties": {
                "file_path": {"type": "string", "description": "Path to PDF file"},
                "output_dir": {
                    "type": "string",
                    "description": "Output directory for split pages",
                },
                "pages": {
                    "type": "string",
                    "description": "Page ranges like '1-5,7,10-12' (optional, default: all)",
                },
            },
            "required": ["file_path", "output_dir"],
        },
    ),
    Tool(
        name="pdf_metadata",
        description="Extract metadata from a PDF file (title, author, pages, etc).",
        inputSchema={
            "type": "object",
            "properties": {
                "file_path": {"type": "string", "description": "Path to PDF file"}
            },
            "required": ["file_path"],
        },
    ),
    # XLSX Tools
    Tool(
        name="xlsx_read",
        description="Read Excel file and return data as JSON. Can read specific sheet or all sheets.",
        inputSchema={
            "type": "object",
            "properties": {
                "file_path": {"type": "string", "description": "Path to Excel file"},
                "sheet_name": {
                    "type": "string",
                    "description": "Specific sheet name (optional, default: all sheets)",
                },
            },
            "required": ["file_path"],
        },
    ),
    Tool(
        name="xlsx_analyze",
        description="Analyze Excel file - get statistics, structure, column types, and summary stats.",
        inputSchema={
            "type": "object",
            "properties": {
                "file_path": {"type": "string", "description": "Path to Excel file"},
                "sheet_name": {
                    "type": "string",
                    "description": "Specific sheet name (optional)",
                },
            },
            "required": ["file_path"],
        },
    ),
    Tool(
        name="xlsx_write",
        description="Write data to Excel file. Data should be a dict with sheet names as keys and arrays of records as values.",
        inputSchema={
            "type": "object",
            "properties": {
                "data": {
                    "type": "object",
                    "description": "Dict with sheet names as keys, arrays of records as values",
                },
                "output_path": {
                    "type": "string",
                    "description": "Output path for Excel file",
                },
            },
            "required": ["data", "output_path"],
        },
    ),
    Tool(
        name="xlsx_to_csv",
        description="Convert Excel sheets to CSV files.",
        inputSchema={
            "type": "object",
            "properties": {
                "file_path": {"type": "string", "description": "Path to Excel file"},
                "output_dir": {
                    "type": "string",
                    "description": "Output directory for CSV files",
                },
            },
            "required": ["file_path", "output_dir"],
        },
    ),
    # DOCX Tools
    Tool(
        name="docx_extract_text",
        description="Extract text content from a Word document including tables.",
        inputSchema={
            "type": "object",
            "properties": {
                "file_path": {"type": "string", "description": "Path to Word document"}
            },
            "required": ["file_path"],
        },
    ),
    Tool(
        name="docx_to_markdown",
        description="Convert Word document to markdown using pandoc. Can preserve tracked changes.",
        inputSchema={
            "type": "object",
            "properties": {
                "file_path": {"type": "string", "description": "Path to Word document"},
                "track_changes": {
                    "type": "string",
                    "enum": ["accept", "reject", "all"],
                    "default": "all",
                },
            },
            "required": ["file_path"],
        },
    ),
    Tool(
        name="docx_metadata",
        description="Extract metadata from Word document (author, title, dates, etc).",
        inputSchema={
            "type": "object",
            "properties": {
                "file_path": {"type": "string", "description": "Path to Word document"}
            },
            "required": ["file_path"],
        },
    ),
    Tool(
        name="docx_unpack",
        description="Unpack DOCX file to raw XML files for advanced editing.",
        inputSchema={
            "type": "object",
            "properties": {
                "file_path": {"type": "string", "description": "Path to Word document"},
                "output_dir": {
                    "type": "string",
                    "description": "Output directory for unpacked files",
                },
            },
            "required": ["file_path", "output_dir"],
        },
    ),
    Tool(
        name="docx_pack",
        description="Pack XML files back into a DOCX file.",
        inputSchema={
            "type": "object",
            "properties": {
                "input_dir": {
                    "type": "string",
                    "description": "Directory with unpacked DOCX files",
                },
                "output_path": {
                    "type": "string",
                    "description": "Output path for packed DOCX",
                },
            },
            "required": ["input_dir", "output_path"],
        },
    ),
    # PPTX Tools
    Tool(
        name="pptx_extract_text",
        description="Extract text content from PowerPoint slides including tables.",
        inputSchema={
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "Path to PowerPoint file",
                }
            },
            "required": ["file_path"],
        },
    ),
    Tool(
        name="pptx_to_markdown",
        description="Convert PowerPoint to markdown using markitdown.",
        inputSchema={
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "Path to PowerPoint file",
                }
            },
            "required": ["file_path"],
        },
    ),
    Tool(
        name="pptx_thumbnails",
        description="Generate thumbnail grid images of PowerPoint slides.",
        inputSchema={
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "Path to PowerPoint file",
                },
                "output_dir": {
                    "type": "string",
                    "description": "Output directory for thumbnails",
                },
                "cols": {
                    "type": "integer",
                    "description": "Number of columns in grid (default: 5)",
                    "default": 5,
                },
            },
            "required": ["file_path", "output_dir"],
        },
    ),
    Tool(
        name="pptx_inventory",
        description="Get text inventory from PowerPoint - all shapes with their positions and content.",
        inputSchema={
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "Path to PowerPoint file",
                },
                "output_path": {
                    "type": "string",
                    "description": "Output path for inventory JSON",
                },
            },
            "required": ["file_path", "output_path"],
        },
    ),
    Tool(
        name="pptx_replace",
        description="Replace text in PowerPoint slides using a replacements JSON file.",
        inputSchema={
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "Path to PowerPoint file",
                },
                "replacements_json": {
                    "type": "string",
                    "description": "Path to replacements JSON file",
                },
                "output_path": {
                    "type": "string",
                    "description": "Output path for modified PowerPoint",
                },
            },
            "required": ["file_path", "replacements_json", "output_path"],
        },
    ),
    Tool(
        name="pptx_metadata",
        description="Extract metadata from PowerPoint file.",
        inputSchema={
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "Path to PowerPoint file",
                }
            },
            "required": ["file_path"],
        },
    ),
    Tool(
        name="pptx_unpack",
        description="Unpack PPTX file to raw XML files for advanced editing.",
        inputSchema={
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "Path to PowerPoint file",
                },
                "output_dir": {
                    "type": "string",
                    "description": "Output directory for unpacked files",
                },
            },
            "required": ["file_path", "output_dir"],
        },
    ),
    Tool(
        name="pptx_pack",
        description="Pack XML files back into a PPTX file.",
        inputSchema={
            "type": "object",
            "properties": {
                "input_dir": {
                    "type": "string",
                    "description": "Directory with unpacked PPTX files",
                },
                "output_path": {
                    "type": "string",
                    "description": "Output path for packed PPTX",
                },
            },
            "required": ["input_dir", "output_path"],
        },
    ),
]


# ============================================================================
# TOOL HANDLER
# ============================================================================


async def handle_tool_call(name: str, arguments: dict[str, Any]) -> str:
    """Handle MCP tool calls."""
    try:
        # PDF Tools
        if name == "pdf_extract_text":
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

mcp_server = Server("document-skills")


@mcp_server.list_tools()
async def list_tools() -> list[Tool]:
    """List available tools."""
    return TOOLS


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
        return JSONResponse(
            {
                "status": "ok",
                "server": "document-skills",
                "tools": len(TOOLS),
                "categories": {"pdf": 5, "xlsx": 4, "docx": 5, "pptx": 8},
            }
        )

    async def handle_info(request):
        return JSONResponse(
            {
                "name": "Document Skills MCP Server",
                "version": "1.0.0",
                "description": "MCP server for document manipulation (PDF, XLSX, DOCX, PPTX)",
                "tools": [t.name for t in TOOLS],
                "mcp_endpoint": "/mcp/messages",
            }
        )

    routes = [
        Route("/mcp/messages", endpoint=handle_sse_get, methods=["GET"]),
        Route("/mcp/messages", endpoint=handle_sse_post, methods=["POST"]),
        Route("/health", endpoint=handle_health),
        Route("/", endpoint=handle_info),
    ]

    return Starlette(routes=routes)


def run_http(host: str = "0.0.0.0", port: int = 8421):  # noqa: S104
    """Run MCP server over HTTP/SSE.

    Note: Binds to all interfaces (0.0.0.0) by default for container/server deployment.
    Use firewall rules to restrict access in production.
    """
    app = create_sse_app()
    logger.info(f"Starting Document Skills MCP server on http://{host}:{port}")
    logger.info(f"MCP endpoint: http://{host}:{port}/mcp/messages")
    logger.info(f"Health check: http://{host}:{port}/health")
    uvicorn.run(app, host=host, port=port, log_level="info")


if __name__ == "__main__":
    import sys

    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8421
    run_http(port=port)
