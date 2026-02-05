# AI-Powered Presentation Generation System - Design Document

**Date:** 2026-02-05
**Status:** Approved for Implementation
**Author:** Claude Code + Willard

## Executive Summary

Integration of Phase 2 templating system with agentic AI orchestration to create an autonomous presentation generation pipeline. The system learns from existing slide libraries, reuses proven content, and generates brand-consistent presentations with 90% visual fidelity to source material.

**Key Innovation:** Slide Decomposition Engine reverse-engineers existing presentations into reusable design components, enabling AI to reproduce the exact look and feel of marketing-approved slides.

## Goals

1. **Autonomous generation** with clarification when uncertain
2. **90% visual fidelity** to source material through component library
3. **Production efficiency**: 30-50s generation time, right-sized models, heavy caching
4. **User confirmation workflow**: Preview → approve → generate
5. **Continuous improvement**: Missing data logging drives library expansion
6. **Future-ready**: Foundation for human-in-the-loop GTM mode

## System Architecture

### Three-Layer Architecture

```
┌─────────────────────────────────────────────────────────┐
│         Content Intelligence Layer (Agentic)             │
│  Clarification → Evidence Gathering → Orchestration →    │
│  Content Generation                                      │
└─────────────────────────────────────────────────────────┘
                           ↓
┌─────────────────────────────────────────────────────────┐
│      Presentation Assembly Layer (Phase 2 Templating)    │
│  Blueprint → Strategy Selection → Slide Generation       │
└─────────────────────────────────────────────────────────┘
                           ↓
┌─────────────────────────────────────────────────────────┐
│         Asset Management Layer (Libraries)               │
│  Component Library | Solutions Library | Image Catalog   │
│  Pattern Database | Logo Registry | Missing Data Logger  │
└─────────────────────────────────────────────────────────┘
```

### Data Flow

```
User Prompt
    ↓
[Clarification Agent] ← qwen2.5:7b (3-5s)
    ↓ (asks questions if ambiguous)
[Evidence Gathering Agent] ← Hybrid: SQL + qwen2.5:7b + gpt-oss:120b
    ↓ (database + libraries + component search)
[Presentation Orchestration Agent] ← gpt-oss:120b (10-15s, single call)
    ↓ (decides REUSE/TEMPLATE/GENERATE per slide)
Preview Generated
    ↓
User Confirmation ← Can modify slide selections
    ↓
[Content Generation Agent] ← qwen2.5:7b batched (15-20s)
    ↓ (parallel generation)
[Assembly Agent] ← No LLM, deterministic (<2s)
    ↓ (combines reused + generated slides)
Final PowerPoint (30-50s total)
```

## Phase 0: Slide Decomposition Engine (Foundation)

**Critical first step:** Extract and catalog all design components from Slide Library for 90% visual fidelity.

### Component Extraction

```python
# New module: templating_system/extraction/slide_decomposer.py

class SlideDecomposer:
    """Extract all components and metadata from existing slides"""

    def decompose_slide(self, slide_path: str) -> SlideBlueprint:
        """
        Extract complete slide structure:
        1. Formatting metadata (fonts, colors, spacing, alignment)
        2. Individual components (text, shapes, images, charts)
        3. Layout relationships (positioning, grouping, z-order)
        """
```

### Extraction Categories

**1. Formatting Metadata**
```json
{
    "fonts": {
        "title": "Foundever Sans Bold 32pt",
        "body": "Foundever Sans 18pt"
    },
    "colors": {
        "primary": "#1A5F7A",
        "accent": "#FF6B35",
        "text": "#2C3E50"
    },
    "spacing": {
        "title_top": 0.5,
        "title_height": 0.8,
        "content_margin": 1.0
    },
    "alignment": {
        "title": "left",
        "bullets": "left",
        "footer": "center"
    }
}
```

**2. Component Export**
- Extract each shape/object as PNG or SVG
- Store position, size, z-order, styling
- Create visual hash for similarity matching
- Maintain linkage to source slide

**3. VL Model Classification**
```json
{
    "visual_type": "bar_chart | logo | icon | photo | diagram",
    "semantic_label": "cost_reduction_chart | company_logo",
    "text_detected": "OCR extracted text",
    "contains_data": true,
    "color_scheme": ["#1A5F7A", "#FF6B35"],
    "confidence": 0.95
}
```

### Component Reusability Classification

**UNIVERSAL Components** (appears in 10+ slides across types)
- Company logo, footer, common icons
- Decorative shapes used broadly
- Standard dividers, bullets

**SLIDE_TYPE_SPECIFIC** (only for specific slide types)
- Comparison table layout (comparison slides only)
- 2-column divider (2-col bullet slides only)
- Case study banner (case studies only)

**UNIQUE** (one-off content)
- Specific client logos
- Custom charts with specific data
- Unique photos

### Component Library Database

```sql
CREATE TABLE component_library (
    component_id TEXT PRIMARY KEY,
    visual_hash TEXT,
    component_type TEXT,
    vl_classification JSON,
    reusability TEXT,  -- UNIVERSAL | SLIDE_TYPE_SPECIFIC | UNIQUE
    source_slides TEXT[],
    export_path TEXT,
    formatting_rules JSON,
    usage_count INTEGER
);

CREATE TABLE slide_patterns (
    pattern_id TEXT PRIMARY KEY,
    slide_type TEXT,
    variant TEXT,
    component_ids TEXT[],
    layout_rules JSON,
    source_example TEXT,
    visual_fidelity_score FLOAT
);
```

### 90% Visual Fidelity Strategy

- **Exact match (100%)**: UNIVERSAL components placed identically
- **Pattern match (95%)**: SLIDE_TYPE_SPECIFIC layouts applied precisely
- **Intelligent adaptation (90%)**: Content fits learned patterns with adjustments
- **Generated fallback (70%)**: Only when no pattern exists

## Agent Architecture

### 1. Clarification Agent (qwen2.5:7b)

**Purpose:** Parse user prompt and resolve ambiguities upfront

**Triggers clarification when:**
- Prompt is ambiguous or contradictory
- Missing critical information
- Multiple valid interpretations exist

**Output:** Validated requirements specification

### 2. Evidence Gathering Agent (Hybrid)

**Purpose:** Comprehensive discovery of all relevant materials

**Three-tier search strategy:**
1. **No LLM**: Direct SQL queries, file path lookups, metadata searches (80% of queries)
2. **Fast path** (qwen2.5:7b): Pattern matching, simple classification
3. **Complex path** (gpt-oss:120b): Document analysis, complex synthesis

**Searches:**
- Database: 2,506 Foundever solutions
- Solutions Library: Exact-reuse slides (products, case studies, standard sections)
- Slide Library: Patterns and templates
- Component Library: Visual elements and layouts
- Image Catalog: Charts, photos, diagrams

**Output:** Evidence package with confidence scores + missing data log

### 3. Presentation Orchestration Agent (gpt-oss:120b)

**Purpose:** Strategic decision-making for entire presentation

**Single focused call (10-15s):**
- Review evidence package
- Decide sourcing strategy per slide
- Create detailed blueprint
- Present options when multiple valid choices exist

**Sourcing Priority:**
1. **REUSE**: Exact slides from Solutions Library
2. **TEMPLATE**: Apply learned patterns from Component Library
3. **GENERATE**: Create fresh content with LLM

**Output:** Presentation blueprint (JSON schema)

### 4. Content Generation Agent (qwen2.5:7b)

**Purpose:** Parallel generation of fresh content

**Optimizations:**
- Batched API calls (5-10 slides at once)
- Template-driven to minimize tokens
- Can skip LLM entirely for template-only slides

**Output:** Structured content ready for templating

### 5. Assembly Agent (No LLM)

**Purpose:** Deterministic final assembly

**Process:**
- Copy REUSE slides as-is
- Apply TEMPLATE patterns with components
- Generate GENERATE slides via Phase 2 strategies
- Ensure brand consistency (colors, fonts, logos)
- Combine into final presentation

**Output:** PowerPoint file

## Presentation Blueprint Schema

The blueprint is the contract between agentic agents and templating system:

```json
{
    "presentation_id": "uuid",
    "title": "Bank 24 Collections Pitch",
    "metadata": {
        "created": "2026-02-05T19:30:00Z",
        "framework": "standard_pitch",
        "user_prompt": "original prompt text",
        "theme": "FOUNDEVER_THEME"
    },
    "slides": [
        {
            "slide_number": 1,
            "source_type": "REUSE",
            "source_path": "Solutions Library/EverSuite/title.pptx",
            "strategy": "title_slide",
            "variant": "centered",
            "content": null
        },
        {
            "slide_number": 2,
            "source_type": "TEMPLATE",
            "template_id": "bullet_2col_pattern_037",
            "strategy": "bullet_slide",
            "variant": "two_column",
            "content": {
                "title": "Cost Reduction Benefits",
                "bullets": ["40% operational savings", "..."]
            }
        },
        {
            "slide_number": 3,
            "source_type": "GENERATE",
            "strategy": "table_slide",
            "variant": "comparison",
            "content": {
                "title": "Before/After Comparison",
                "table_data": {
                    "headers": ["Metric", "Before", "After", "Change"],
                    "rows": [...]
                }
            }
        }
    ],
    "brand_consistency": {
        "color_palette": "foundever_primary",
        "logo_placement": "top_right",
        "font_family": "Foundever Sans"
    }
}
```

## User Confirmation Workflow

**Two-Phase Generation for Production Efficiency**

### Phase 1: Preview & Confirmation (10-15s)

```
1. Slide Decision
   - Identify all available content
   - Create presentation outline
   - Mark each slide: [REUSE], [TEMPLATE], or [GENERATE]

2. Template Base Creation
   - Match [TEMPLATE] slides to learned patterns
   - Create lightweight specifications

3. Quick Summary
   ┌─────────────────────────────────────────────┐
   │ Presentation Preview: "Bank 24 Collections" │
   │                                             │
   │ Slide 1: [REUSE] Title - EverSuite         │
   │ Slide 2: [REUSE] Case Study - Bank 18      │
   │ Slide 3: [TEMPLATE] Benefits (2-col)       │
   │ Slide 4: [GENERATE] Comparison Table       │
   │ Slide 5: [REUSE] Next Steps                │
   │                                             │
   │ Total: 5 slides                             │
   │ Reused: 3, Templates: 1, Generated: 1      │
   │ Estimated time: 25s                         │
   │                                             │
   │ Confirm? [Yes/Options/Cancel]               │
   └─────────────────────────────────────────────┘

4. User Options
   - Yes: Proceed to Phase 2
   - Options: Modify slide selections
   - Cancel: Return to clarification
```

### Phase 2: Final Generation (20-30s)

Only executed after user confirms:
- Copy [REUSE] slides (fast)
- Apply [TEMPLATE] patterns (medium)
- Generate [GENERATE] slides (slower)
- Assemble with brand consistency
- Return completed PowerPoint

## MCP Tool Design

```python
# Tool 1: Create preview
generate_presentation_preview(prompt: str, framework: Optional[str])
→ Returns: {preview_summary, preview_id}

# Tool 2: Modify preview (optional)
modify_preview(preview_id: str, changes: dict)
→ Returns: {updated_preview_summary}

# Tool 3: Confirm and generate
confirm_and_generate(preview_id: str)
→ Returns: {job_id}  # Async processing

# Tool 4: Check status
check_presentation_status(job_id: str)
→ Returns: {status, progress, estimated_time}

# Tool 5: Get result
get_presentation(job_id: str)
→ Returns: {pptx_file} or {error}
```

**Async Job Processing:**
- Returns immediately to MCP client
- Runs generation in background
- Client polls for completion
- Supports concurrent requests

## Asset Management Layer

### Solutions Library Structure

```
Solutions Library/
├── Products/
│   ├── EverSuite/
│   │   ├── overview.pptx
│   │   ├── features.pptx
│   │   └── pricing.pptx
│   └── RPA/
├── Case Studies/
│   ├── Bank 18 - Collections/
│   │   └── marketing_approved.pptx
│   └── Bank 23 - Collections Optimization/
├── Standard Sections/
│   ├── company_overview.pptx
│   ├── why_foundever.pptx
│   └── next_steps.pptx
└── metadata.json
```

### Image Catalog System

- **One-time extraction**: All images from Slide Library
- **VL classification**: Charts, photos, diagrams, logos, icons
- **Metadata storage**: `{image_path, type, description, source_deck, usage_context}`
- **Search capability**: "Find all bar charts about cost reduction"
- **Reuse in generation**: AI pulls appropriate images for new slides

### Logo Management Framework

```
logos/
├── client_logos/
├── partner_logos/
├── foundever_branding/
└── logo_registry.json  # Usage rules and metadata
```

### Missing Data Logger

```sql
CREATE TABLE missing_data_log (
    id INTEGER PRIMARY KEY,
    timestamp DATETIME,
    prompt TEXT,
    missing_item_type TEXT,
    missing_item_name TEXT,
    workaround_used TEXT,
    user_feedback TEXT,
    resolution_status TEXT
);
```

**Purpose:** Track gaps to prioritize library expansion

## Performance Optimization

### Caching Strategy

**Three-tier cache:**

1. **L1: In-memory** (session)
   - Loaded patterns
   - Current evidence package
   - Preview blueprints

2. **L2: Redis** (cross-session)
   - Evidence query results (1 hour TTL)
   - Pattern matches
   - Component lookups

3. **L3: Disk** (persistent)
   - Precomputed library index
   - Extracted image catalog
   - Component database

**Cache hit target:** >80%

### Model Usage Optimization

- **80% non-LLM**: Direct queries, exact matching
- **15% small model** (qwen2.5:7b): Fast classification
- **5% large model** (gpt-oss:120b): Complex analysis only

### Batch Operations

- Parallel slide generation (5-10 at once)
- Async job processing
- Background indexing updates

## Error Handling

### Graceful Degradation

```python
# Three-tier fallback at each stage

try:
    # Try exact reuse
    slide = solutions_library.get(product_name)
except NotFoundError:
    log_missing_data(product_name, 'product_slide')
    try:
        # Fallback: Template from pattern
        template = pattern_library.find_similar(product_name)
        slide = generate_from_template(template)
    except NotFoundError:
        # Final fallback: Generate from scratch
        slide = generate_with_llm(product_name)
```

### Validation Checks

- Blueprint schema validation before generation
- Brand consistency verification
- Component availability checks
- Visual fidelity scoring

## Implementation Roadmap

### Phase 0: Foundation (Week 1)
**Goal:** Build component library for 90% visual fidelity

- [ ] Create `templating_system/extraction/` module
- [ ] Implement `SlideDecomposer` class
- [ ] Extract all components from Slide Library
- [ ] Run VL model classification on components
- [ ] Build component database with reusability classifications
- [ ] Create pattern database with layout rules
- [ ] Validate: Can reproduce 3 sample slides with 90%+ fidelity

### Phase 1: Evidence & Bridge (Week 2)
**Goal:** Connect agentic to templating system

- [ ] Create `agentic/agents/evidence_gathering_agent.py`
- [ ] Implement database queries (2,506 solutions)
- [ ] Implement library search (Solutions + Slide + Component)
- [ ] Build missing data logger (SQLite)
- [ ] Create `agentic/bridge/presentation_generator.py`
- [ ] Implement blueprint schema and validation
- [ ] Test: Prompt → evidence package → blueprint → simple deck

### Phase 2: Preview System (Week 3)
**Goal:** User confirmation workflow

- [ ] Create `agentic/agents/clarification_agent.py`
- [ ] Implement prompt parsing and question generation
- [ ] Create `agentic/agents/orchestration_agent.py`
- [ ] Implement preview generation (REUSE/TEMPLATE/GENERATE decisions)
- [ ] Build MCP tools: `generate_preview`, `modify_preview`
- [ ] Test: Full preview → modify → confirm cycle

### Phase 3: Content Generation (Week 4)
**Goal:** End-to-end generation

- [ ] Create `agentic/agents/content_generation_agent.py`
- [ ] Implement batched generation (qwen2.5:7b)
- [ ] Create Assembly Agent (deterministic)
- [ ] Implement slide reuse (copy from existing)
- [ ] Implement template application (component library)
- [ ] Build MCP tools: `confirm_and_generate`, `get_presentation`
- [ ] Test: Complete workflow with mixed presentation

### Phase 4: Asset Management (Week 5)
**Goal:** Full library integration

- [ ] Create Solutions Library structure
- [ ] Extract all images from Slide Library
- [ ] Build image catalog with VL classification
- [ ] Implement logo management framework
- [ ] Add pattern library indexing
- [ ] Test: Evidence gathering with full asset awareness

### Phase 5: Production Hardening (Week 6)
**Goal:** Production-ready performance

- [ ] Implement Redis caching
- [ ] Add async job processing
- [ ] Build comprehensive error handling
- [ ] Optimize batch operations
- [ ] Add monitoring and logging
- [ ] Load test: 10 concurrent requests
- [ ] Validate: 30-50s generation time target

### Phase 6: Brand Consistency (Week 7)
**Goal:** Foundever brand compliance

- [ ] Implement brand consistency checks
- [ ] Validate color palette enforcement
- [ ] Test universal component placement
- [ ] Verify logo usage compliance
- [ ] Test: Generate 10 decks, verify 90%+ visual fidelity

## Success Metrics

### Performance Targets
- **Preview generation:** <15s
- **Full generation:** 30-50s
- **Visual fidelity:** 90%+ match to source
- **Cache hit rate:** >80%
- **Preview approval rate:** >80%

### Quality Targets
- **Brand consistency:** 100% (enforced)
- **Component reuse:** >60% of slides use library components
- **User satisfaction:** >85% approval on generated presentations
- **Missing data resolution:** <2 weeks from log to library

### Cost Optimization
- **LLM usage:** <20% of total processing time
- **Cache effectiveness:** >80% hit rate
- **Throughput:** Handle 20 presentations/hour

## Future Enhancements

### Human-in-the-Loop Mode (Phase 8+)
- UI for framing guidance and GTM strategy
- Iterative refinement workflow
- Approval checkpoints throughout generation
- Integration with sales team feedback

### Advanced Features
- Multi-language support
- Video/animation integration
- Real-time collaboration
- Version control and presentation history
- A/B testing different slide combinations
- Analytics on slide effectiveness

## Technical Stack

### Core Technologies
- **Python 3.12+**: Primary language
- **python-pptx 0.6.21+**: PowerPoint manipulation
- **Ollama**: Local LLM hosting (qwen2.5:7b, gpt-oss:120b)
- **PostgreSQL**: Database for Foundever solutions
- **SQLite**: Component library and missing data logger
- **Redis**: Cross-session caching
- **Vision-Language Model**: Component classification (TBD - likely LLaVA or Qwen-VL)

### Integration Points
- **MCP Server**: Async tool integration
- **Phase 2 Templating System**: Slide generation
- **Existing Agentic Agents**: Classification, voice compliance, database integration

## Risk Mitigation

### Technical Risks
- **VL model accuracy**: Validate with sample slides before full extraction
- **Visual fidelity goals**: Start with 80%, iterate to 90%
- **Performance under load**: Implement throttling and queuing
- **Cache invalidation**: Version library index, detect changes

### Product Risks
- **User acceptance**: Preview workflow ensures alignment before generation
- **Library completeness**: Missing data logger drives continuous improvement
- **Brand compliance**: Automated checks prevent violations

## Appendix: Code Organization

```
document_skills_mcp/
├── templating_system/              # Phase 2 (existing)
│   ├── core/
│   ├── strategies/
│   └── extraction/                 # NEW
│       ├── slide_decomposer.py
│       ├── component_classifier.py
│       └── vl_analyzer.py
├── agentic/
│   ├── agents/
│   │   ├── clarification_agent.py        # NEW
│   │   ├── evidence_gathering_agent.py   # NEW
│   │   ├── orchestration_agent.py        # NEW
│   │   ├── content_generation_agent.py   # NEW
│   │   ├── classification_agent.py       # existing
│   │   ├── database_agent.py             # existing
│   │   └── voice_compliance_agent.py     # existing
│   ├── bridge/                            # NEW
│   │   └── presentation_generator.py
│   └── orchestration/                     # existing
├── Slide Library/                  # existing - patterns
├── Solutions Library/              # NEW - exact reuse
│   ├── Products/
│   ├── Case Studies/
│   └── Standard Sections/
├── component_library/              # NEW
│   ├── universal/
│   ├── slide_specific/
│   ├── unique/
│   └── component_db.sqlite
├── image_catalog/                  # NEW
│   ├── charts/
│   ├── photos/
│   ├── diagrams/
│   └── image_index.sqlite
├── logos/                          # NEW
│   ├── client_logos/
│   ├── partner_logos/
│   └── foundever_branding/
└── logs/
    └── missing_data.sqlite         # NEW
```

---

## Approval & Sign-off

**Design Status:** ✅ Approved
**Ready for Implementation:** Yes
**Next Steps:** Set up git worktree and create detailed implementation plan

