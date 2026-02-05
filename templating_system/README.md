# PowerPoint Templating System

A unified, format-preserving, AI-powered, brand-aware PowerPoint generation system combining the best concepts from multiple open-source projects.

## Overview

This system provides a comprehensive solution for programmatically generating and manipulating PowerPoint presentations while preserving formatting, maintaining brand consistency, and leveraging AI for content generation.

### Key Features

- **Format Preservation**: Extract and preserve styling from existing presentations (PPT-Translator concepts)
- **Intermediate Representation**: Clean separation of content, layout, and styling (prizm architecture)
- **Layout Engine**: Professional box model calculations and positioning (dom-to-pptx concepts)
- **AI Integration**: LLM-powered content generation with multi-model support
- **Brand Awareness**: Consistent application of theme colors, fonts, and styling
- **Multiple Format Support**: JSON, Markdown, PowerPoint interoperability

## Architecture

```
templating_system/
├── core/                    # Core infrastructure
│   ├── ir_models.py        # Intermediate Representation (IR) data structures
│   ├── layout_engine.py    # Layout calculations and positioning
│   ├── property_extractor.py  # Extract properties from existing slides
│   └── ir_converter.py     # Format conversions (IR ↔ JSON/Markdown/PPTX)
├── strategies/             # Slide-specific generation strategies
├── generators/             # Content generators (LLM integration)
├── utils/                  # Utility functions
├── api/                    # FastAPI backend (future)
└── tests/                  # Test suite
```

## Installation

### Requirements

- Python 3.10+
- python-pptx 0.6.21+

### Install Dependencies

```bash
cd templating_system
pip install -r requirements.txt
```

### Basic Setup

```bash
# Install core dependencies
pip install python-pptx

# For development
pip install -r requirements.txt
```

## Quick Start

### 1. Working with IR Models

```python
from templating_system.core import ContentItem, ContentType, FOUNDEVER_THEME

# Create content
title = ContentItem(
    type=ContentType.HEADING1,
    content="Executive Summary",
    font_name="Foundever Sans Bold",
    font_size=44,
    bold=True
)

bullets = ContentItem(
    type=ContentType.BULLET_LIST,
    content=[
        "Increased efficiency by 68x",
        "Reduced costs by 40%",
        "Improved quality metrics"
    ]
)
```

### 2. Extracting from Existing Presentations

```python
from templating_system.core import PowerPointPropertyExtractor

# Extract properties
extractor = PowerPointPropertyExtractor("template.pptx")
items = extractor.extract_slide_to_ir(slide_index=0)

# Extract theme
theme = extractor.create_theme_from_slide("template.pptx", 0, "Custom Theme")
print(f"Theme: {theme.font_family}, {theme.accent_color}")
```

### 3. Layout and Positioning

```python
from templating_system.core import PowerPointLayoutEngine
from pptx import Presentation

# Create presentation
prs = Presentation()
slide = prs.slides.add_slide(prs.slide_layouts[6])

# Use layout engine
engine = PowerPointLayoutEngine(slide)

# Add positioned content
engine.add_positioned_shape(
    'textbox',
    left=1.0, top=1.0,
    width=8.0, height=1.5,
    properties={
        'text': 'Welcome to Our Presentation',
        'font_name': 'Arial',
        'font_size': 32,
        'bold': True
    }
)

prs.save('output.pptx')
```

### 4. Format Conversions

```python
from templating_system.core import IRConverter

# IR to JSON
json_str = IRConverter.ir_to_json(items)

# IR to Markdown
markdown = IRConverter.ir_to_markdown(items)

# Render to PowerPoint
IRConverter.render_ir_to_presentation(
    items,
    'output.pptx',
    theme=FOUNDEVER_THEME,
    title="Generated Presentation"
)
```

## Core Modules

### ir_models.py

Defines the Intermediate Representation (IR) architecture:

- **ContentItem**: Hierarchical content representation supporting nested structures
- **ContentType**: 20+ content types (text, bullets, images, tables, code blocks, etc.)
- **Theme**: Color scheme and font definitions
- **SlideLayout**: Layout structure definitions

**Key Concepts:**
- Separation of content from presentation
- Recursive tree structure for complex layouts
- Rich metadata for styling and positioning

### layout_engine.py

Professional layout calculations:

- **Box Model**: Scale and offset calculations
- **Coordinate Transformations**: px → inches conversion
- **Content Fitting**: Automatic scaling and centering
- **Shadow Conversion**: Cartesian → Polar for PowerPoint
- **Border Radius**: CSS-spec compliant clamping

### property_extractor.py

Format-preserving extraction:

- **Text Properties**: Font, size, color, bold, italic, alignment
- **Shape Properties**: Position, size, type
- **Style Properties**: Fills, borders, spacing
- **Theme Extraction**: Colors and fonts from existing slides

### ir_converter.py

Format interoperability:

- **JSON Serialization**: IR ↔ JSON for APIs
- **Markdown Support**: IR ↔ Markdown for text editing
- **PowerPoint Rendering**: IR → PPTX with theme application
- **Extraction Wrapper**: PPTX → IR convenience methods

## Testing

All core modules include comprehensive test suites in their `if __name__ == "__main__"` blocks.

### Run Tests

```bash
# Test IR models
python3 -m templating_system.core.ir_models

# Test layout engine
python3 -m templating_system.core.layout_engine

# Test property extractor
python3 -m templating_system.core.property_extractor

# Test IR converter
python3 -m templating_system.core.ir_converter
```

### Run All Tests

```bash
pytest templating_system/tests/
```

## Project Roadmap

### Phase 1: Foundation ✅ (Completed)

- [x] IR models (prizm concepts)
- [x] Layout engine (dom-to-pptx concepts)
- [x] Property extractor (PPT-Translator concepts)
- [x] IR converter (format transformations)
- [x] Package structure and documentation

### Phase 2: Strategy Pattern (Next)

- [ ] Slide-specific generation strategies
- [ ] Title slide strategy
- [ ] Bullet slide strategy
- [ ] Image+text slide strategy
- [ ] Table slide strategy
- [ ] Chart slide strategy

### Phase 3: LLM Integration

- [ ] Multi-model LLM support (qwen2.5:7b, gpt-oss:120b)
- [ ] Content generation from claims database
- [ ] Intelligent slide type selection
- [ ] Content structuring and formatting

### Phase 4: End-to-End Pipeline

- [ ] Complete presentation generation workflow
- [ ] Batch processing support
- [ ] Template library integration
- [ ] Variable replacement system

### Phase 5: API Layer

- [ ] FastAPI backend
- [ ] RESTful endpoints
- [ ] WebSocket support for streaming
- [ ] Authentication and authorization

### Phase 6: MCP Integration

- [ ] 41 unified MCP tools across 5 categories
- [ ] Template management tools
- [ ] Generation tools
- [ ] Extraction tools
- [ ] Analysis tools
- [ ] Utility tools

### Phase 7: Advanced Features

- [ ] SmartArt template support
- [ ] Animation and transition support
- [ ] Collaborative editing
- [ ] Version control integration

### Phase 8: Production Hardening

- [ ] Performance optimization
- [ ] Error handling and recovery
- [ ] Monitoring and logging
- [ ] Documentation and examples

## Design Principles

1. **Separation of Concerns**: Content, layout, and styling are independent
2. **Format Preservation**: Never lose existing formatting
3. **Brand Consistency**: Automatic theme application
4. **Extensibility**: Easy to add new content types and strategies
5. **Testability**: Comprehensive test coverage at every layer
6. **Performance**: Efficient processing for batch operations

## Integration with Existing Systems

### Claims Database Integration

```python
# Connect to PostgreSQL
from sqlalchemy import create_engine
engine = create_engine('postgresql://localhost/bpo_enrichment')

# Query claims
claims = session.query(Claim).filter(...).all()

# Generate slides
for claim in claims:
    items = generate_claim_slide(claim)
    # ... render to presentation
```

### Slide Library Integration

```python
# Query slide library
from templating_system.utils import query_slide_library

slides = query_slide_library(
    domain="Collections",
    keywords=["efficiency", "metrics"]
)

# Extract and reuse
for slide in slides:
    items = extractor.extract_slide_to_ir(slide.index)
    # ... incorporate into new presentation
```

## Contributing

### Code Style

- Follow PEP 8
- Use type hints
- Write docstrings for all public APIs
- Include examples in docstrings

### Testing

- Write tests for all new features
- Maintain 80%+ code coverage
- Test edge cases and error conditions

### Documentation

- Update README for new features
- Include code examples
- Document breaking changes

## Architecture Inspiration

This system synthesizes concepts from multiple excellent open-source projects:

- **[prizm](https://github.com/mateohysa/prizm)**: IR architecture and content tree structure
- **[dom-to-pptx](https://github.com/atharva9167j/dom-to-pptx)**: Layout engine and box model
- **[PPT-Translator](https://github.com/ibrahem-mohamedabodeif/PPT-Translator)**: Property extraction
- **[ai-ppt-slide-generator](https://github.com/lixhuixl/ai-ppt-slide-generator)**: Strategy pattern and LLM integration
- **[SmartArtTemplates](https://github.com/JonasMok/SmartArtTemplates)**: Template management

## License

[Add license information]

## Contact

[Add contact information]

## Version History

- **0.1.0** (2026-02-05): Initial foundation release
  - Core IR models
  - Layout engine
  - Property extractor
  - IR converter
  - Basic documentation and tests
