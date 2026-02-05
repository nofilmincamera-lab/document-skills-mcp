# Title Slide Strategy Specification

**Status**: Phase 2 - Strategy Pattern  
**Category**: Slide Generation Strategy  
**Priority**: High (Foundation slide type)  
**Version**: 1.0

---

## Overview

The Title Slide Strategy handles generation of presentation title/cover slides. These slides typically appear at the beginning of presentations and establish the presentation's topic, context, and branding.

### Purpose

- Create professional, brand-consistent title slides
- Support multiple layout variations (centered, left-aligned, with/without imagery)
- Extract and preserve styling from template slides
- Enable dynamic content generation from claims data or user input

### Scope

**In Scope:**
- Title and subtitle text placement
- Logo and branding element positioning
- Background images or solid colors
- Date, author, and metadata placement
- Multiple layout variants (3-5 common patterns)
- Theme-aware styling

**Out of Scope:**
- Animation/transition effects (Phase 7)
- Interactive elements (Future)
- Video backgrounds (Future)

---

## Use Cases

### UC-1: Generate Title Slide from Claims Data
**Actor**: Claims presentation generator  
**Input**: Claim data (client name, solution type, date)  
**Output**: Branded title slide with extracted information

**Flow**:
1. Extract client name, solution domain from claim
2. Generate title: "[Client] - [Solution] Solution"
3. Generate subtitle: "Proposal | [Date]"
4. Apply Foundever theme
5. Position logo and branding elements

### UC-2: Extract Title Slide Template
**Actor**: Template processor  
**Input**: Existing PowerPoint with title slide  
**Output**: IR representation preserving all styling

**Flow**:
1. Identify title slide (usually slide 0 or identified by layout type)
2. Extract title text box properties
3. Extract subtitle properties
4. Extract background, logos, decorative elements
5. Convert to IR format with positioning data

### UC-3: Generate Custom Title Slide
**Actor**: API user/LLM  
**Input**: Title, subtitle, theme selection  
**Output**: Generated slide matching specifications

**Flow**:
1. Validate input (title required, subtitle optional)
2. Select layout variant based on content length
3. Apply theme colors and fonts
4. Position elements using layout engine
5. Return IR or render to PPTX

---

## Layout Variants

### Variant 1: Centered Title (Default)
```
+----------------------------------------------------------+
|                                                          |
|                                                          |
|                     [MAIN TITLE]                         |
|                    [Subtitle Text]                       |
|                                                          |
|                                                          |
|                  [Logo]              [Date]              |
+----------------------------------------------------------+
```

**Characteristics**:
- Title: Centered, large font (44-54pt)
- Subtitle: Centered below title, medium font (24-32pt)
- Logo: Bottom left or bottom center
- Date/metadata: Bottom right
- Background: Solid color or subtle gradient

**When to Use**: Standard presentations, professional proposals

### Variant 2: Left-Aligned with Image
```
+----------------------------------------------------------+
| [MAIN TITLE]                        |                    |
| [Subtitle]                          |   [Hero Image]     |
|                                     |                    |
| [Logo]         [Date]               |                    |
+----------------------------------------------------------+
```

**Characteristics**:
- Title: Left-aligned, bold (40-48pt)
- Subtitle: Left-aligned below title
- Image: Right 40-50% of slide
- Logo and date: Bottom left

**When to Use**: Marketing materials, case studies with strong visuals

### Variant 3: Full-Background Image
```
+----------------------------------------------------------+
|                    [Background Image]                    |
|                                                          |
|           [MAIN TITLE - Light text]                      |
|          [Subtitle - Light text]                         |
|                                                          |
| [Logo]                                          [Date]   |
+----------------------------------------------------------+
```

**Characteristics**:
- Full-bleed background image
- Title: Centered or positioned for readability
- Text: Light color with drop shadow for contrast
- Semi-transparent overlay optional

**When to Use**: Executive presentations, high-impact materials

### Variant 4: Minimalist
```
+----------------------------------------------------------+
|                                                          |
|                                                          |
| [MAIN TITLE]                                             |
| [Thin line separator]                                    |
| [Subtitle]                                               |
|                                                          |
|                                                          |
+----------------------------------------------------------+
```

**Characteristics**:
- Clean, minimal design
- Title: Left-aligned, bold
- Decorative line element
- Minimal branding (small logo)

**When to Use**: Internal presentations, technical documentation

### Variant 5: Section Divider
```
+----------------------------------------------------------+
|                                                          |
|                [LARGE SECTION NUMBER]                    |
|                  [Section Title]                         |
|                                                          |
+----------------------------------------------------------+
```

**Characteristics**:
- Large number or icon
- Section title below
- Used between major sections
- Accent color background

**When to Use**: Multi-section presentations, training materials

---

## Content Structure (IR Format)

### SlideLayout Definition

```python
TitleSlideLayout = SlideLayout(
    name="Title Slide",
    type="title",
    content=ContentItem(
        type=ContentType.COLUMN,
        name="Root",
        content=[
            ContentItem(
                type=ContentType.TITLE,
                name="Main Title",
                content="",  # To be filled
                placeholder="Enter presentation title",
                font_name="Foundever Sans Bold",
                font_size=48,
                bold=True,
                alignment="CENTER",
                left=1.0,
                top=2.5,
                width=11.33,
                height=1.5
            ),
            ContentItem(
                type=ContentType.PARAGRAPH,
                name="Subtitle",
                content="",  # To be filled
                placeholder="Enter subtitle",
                font_name="Foundever Sans",
                font_size=24,
                alignment="CENTER",
                left=1.0,
                top=4.2,
                width=11.33,
                height=0.8
            ),
            ContentItem(
                type=ContentType.IMAGE,
                name="Logo",
                link="",  # Logo path
                left=0.5,
                top=6.5,
                width=1.5,
                height=0.75
            ),
            ContentItem(
                type=ContentType.TEXT,
                name="Date",
                content="",  # Date string
                font_name="Foundever Sans",
                font_size=10,
                alignment="RIGHT",
                left=10.0,
                top=6.8,
                width=2.5,
                height=0.4
            )
        ]
    )
)
```

---

## Theme Integration

### Foundever Branding Requirements

**Colors**:
- Primary text: #09092D (dark blue/purple)
- Accent: #00B4E6 (cyan blue)
- Background: #FFFFFF (white) or #09092D (dark mode)

**Fonts**:
- Titles: Foundever Sans Bold
- Body: Foundever Sans or Foundever Sans Light
- Fallback: Arial, Calibri

**Logo Placement**:
- Standard: Bottom left, 1.5" × 0.75"
- Alternative: Top right corner (smaller, 1" × 0.5")

**Spacing Guidelines**:
- Title margin from top: 2.5" minimum
- Subtitle gap from title: 0.5-0.7"
- Logo margin from edges: 0.5"

---

## Implementation Architecture

### Class Structure

```python
from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any
from ..core import ContentItem, SlideLayout, Theme

class SlideGenerationStrategy(ABC):
    """Base class for all slide generation strategies."""
    
    @abstractmethod
    def generate(self, content: Dict[str, Any], theme: Optional[Theme] = None) -> SlideLayout:
        """Generate slide layout from content."""
        pass
    
    @abstractmethod
    def extract_template(self, slide) -> SlideLayout:
        """Extract template from existing slide."""
        pass
    
    @abstractmethod
    def validate_content(self, content: Dict[str, Any]) -> bool:
        """Validate input content."""
        pass


class TitleSlideStrategy(SlideGenerationStrategy):
    """Strategy for generating title/cover slides."""
    
    def __init__(self, variant: str = "centered"):
        """
        Initialize title slide strategy.
        
        Args:
            variant: Layout variant ("centered", "left_image", "full_bg", "minimal", "section")
        """
        self.variant = variant
        self.layout_engine = PowerPointLayoutEngine(None)
    
    def generate(self, content: Dict[str, Any], theme: Optional[Theme] = None) -> SlideLayout:
        """
        Generate title slide from content.
        
        Args:
            content: Dictionary with keys:
                - title: str (required)
                - subtitle: str (optional)
                - date: str (optional, defaults to today)
                - logo_path: str (optional)
                - background_image: str (optional)
                - author: str (optional)
            theme: Theme to apply (defaults to FOUNDEVER_THEME)
        
        Returns:
            SlideLayout object ready for rendering
        """
        # Implementation here
        pass
    
    def extract_template(self, slide) -> SlideLayout:
        """Extract title slide template from existing slide."""
        # Implementation here
        pass
    
    def validate_content(self, content: Dict[str, Any]) -> bool:
        """Validate that required fields are present."""
        return 'title' in content and len(content['title'].strip()) > 0
    
    def select_variant(self, content: Dict[str, Any]) -> str:
        """Automatically select best layout variant based on content."""
        # Logic to choose variant
        if 'background_image' in content:
            return 'full_bg'
        elif 'hero_image' in content:
            return 'left_image'
        elif content.get('is_section_divider', False):
            return 'section'
        else:
            return 'centered'
```

---

## Content Generation (LLM Integration)

### Prompt Template for Title Generation

```python
TITLE_GENERATION_PROMPT = """
Generate a professional slide title and subtitle for a business proposal presentation.

Context:
- Client: {client_name}
- Solution Domain: {solution_domain}
- Solution Type: {solution_type}
- Presentation Date: {date}

Requirements:
- Title should be clear, professional, and engaging
- Title length: 40-60 characters ideal
- Subtitle should provide context (proposal type, date, etc.)
- Subtitle length: 30-50 characters
- Use proper capitalization
- Avoid jargon unless industry-specific

Return format (JSON):
{{
    "title": "...",
    "subtitle": "..."
}}
"""
```

### Example LLM Call

```python
from .llm_client import get_llm_response

def generate_title_content(claim_data: Dict) -> Dict[str, str]:
    """Generate title and subtitle using LLM."""
    prompt = TITLE_GENERATION_PROMPT.format(
        client_name=claim_data['client_name'],
        solution_domain=claim_data['domain'],
        solution_type=claim_data['solution_type'],
        date=claim_data.get('date', 'Today')
    )
    
    # Use fast model (qwen2.5:7b) for simple tasks
    response = get_llm_response(prompt, model='qwen2.5:7b')
    
    return json.loads(response)
```

---

## Testing Strategy

### Unit Tests

```python
def test_title_slide_generation_centered():
    """Test centered title slide variant generation."""
    strategy = TitleSlideStrategy(variant="centered")
    
    content = {
        'title': 'AI-Powered Collections Optimization',
        'subtitle': 'Proposal for Bank 24 | February 2026',
        'date': '2026-02-05'
    }
    
    layout = strategy.generate(content, theme=FOUNDEVER_THEME)
    
    assert layout.type == 'title'
    assert len(layout.content.content) >= 3  # Title, subtitle, date minimum
    assert layout.content.content[0].type == ContentType.TITLE
    assert layout.content.content[0].content == content['title']
    assert layout.content.content[0].alignment == 'CENTER'


def test_title_slide_validation():
    """Test content validation."""
    strategy = TitleSlideStrategy()
    
    # Valid
    assert strategy.validate_content({'title': 'Test'}) == True
    
    # Invalid
    assert strategy.validate_content({}) == False
    assert strategy.validate_content({'title': ''}) == False
    assert strategy.validate_content({'title': '   '}) == False
```

### Integration Tests

```python
def test_title_slide_end_to_end():
    """Test complete title slide generation and rendering."""
    strategy = TitleSlideStrategy(variant="centered")
    
    content = {
        'title': 'Strategic Partnership Proposal',
        'subtitle': 'Bank 24 Collections Solution',
        'date': '2026-02-05',
        'logo_path': '/path/to/logo.png'
    }
    
    # Generate IR
    layout = strategy.generate(content, theme=FOUNDEVER_THEME)
    
    # Render to PowerPoint
    from ..core import IRConverter
    output_path = '/tmp/test_title_slide.pptx'
    IRConverter.render_ir_to_presentation(
        layout.content.content,
        output_path,
        theme=FOUNDEVER_THEME,
        title=content['title']
    )
    
    # Verify file exists and has content
    assert os.path.exists(output_path)
    
    # Extract back and verify
    from ..core import PowerPointPropertyExtractor
    extractor = PowerPointPropertyExtractor(output_path)
    items = extractor.extract_slide_to_ir(0)
    
    # Verify title was preserved
    title_items = [item for item in items if item.type == ContentType.TITLE]
    assert len(title_items) > 0
    assert content['title'] in title_items[0].content
```

---

## API Interface

### REST API Endpoint

```python
@app.post("/api/v1/slides/title")
async def generate_title_slide(request: TitleSlideRequest) -> TitleSlideResponse:
    """
    Generate a title slide.
    
    Request Body:
    {
        "title": "string (required)",
        "subtitle": "string (optional)",
        "variant": "centered|left_image|full_bg|minimal|section (optional, default: centered)",
        "theme": "foundever|foundever_dark|custom (optional, default: foundever)",
        "content": {
            "date": "string (optional)",
            "author": "string (optional)",
            "logo_path": "string (optional)",
            "background_image": "string (optional)"
        },
        "output_format": "ir|json|pptx (optional, default: ir)"
    }
    
    Response:
    {
        "success": true,
        "slide_layout": {...},  // IR format
        "file_url": "string (if output_format=pptx)",
        "metadata": {
            "variant_used": "centered",
            "theme": "foundever",
            "generation_time_ms": 45
        }
    }
    """
    pass
```

---

## Performance Targets

- **Generation Time**: < 100ms for IR generation
- **Rendering Time**: < 500ms for PPTX output
- **LLM Call** (if used): < 2s for title generation
- **Memory Usage**: < 50MB per slide generation

---

## Future Enhancements (Post-Phase 2)

1. **Animation Support**: Fade-in effects for title elements
2. **Video Backgrounds**: Support for video loops in background
3. **Interactive Elements**: Clickable logos, navigation buttons
4. **A/B Testing**: Multiple variant generation for comparison
5. **Brand Library**: Support for multiple brand templates beyond Foundever
6. **Smart Imagery**: AI-selected background images based on content
7. **Accessibility**: WCAG compliance, screen reader optimization

---

## Questions for Review

1. **Layout Variants**: Do we need additional variants? Any specific Foundever patterns to include?

2. **Content Generation**: Should title generation always use LLM, or have rule-based fallback?

3. **Logo Handling**: Should we support multiple logos (client + Foundever)?

4. **Metadata Fields**: What additional fields should be on title slides (client ID, confidentiality notice, etc.)?

5. **Background Images**: Should we have a curated library of approved background images?

6. **Variant Selection**: Should variant selection be automatic (AI-selected) or always user-specified?

---

## Dependencies

### Core Modules
- `templating_system.core.ir_models`: ContentItem, SlideLayout, Theme
- `templating_system.core.layout_engine`: PowerPointLayoutEngine
- `templating_system.core.property_extractor`: PowerPointPropertyExtractor
- `templating_system.core.ir_converter`: IRConverter

### External Libraries
- `python-pptx`: PowerPoint manipulation
- `ollama` or `openai`: LLM integration (optional)
- `PIL/Pillow`: Image processing (optional)

---

## References

- [ai-ppt-slide-generator Strategy Pattern](https://github.com/lixhuixl/ai-ppt-slide-generator)
- [Foundever Brand Guidelines](#) (internal)
- PowerPoint Best Practices Guide

---

**Document Status**: Draft for Review  
**Next Steps**: Review → Edit → Implement  
**Implementation ETA**: After approval
