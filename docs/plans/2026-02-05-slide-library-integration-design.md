# Slide Library Integration Design
**Date**: 2026-02-05
**Status**: Approved for Implementation

## Vision

Enable users in Claude Web to design PowerPoint decks using the MCP server, which intelligently pulls slides from the 2,506-slide Foundever library, fills them with user content, and outputs to a web editor for refinement with variant cycling.

**Core Principle**: Maximum library reuse, minimum AI generation. The library IS the design system.

---

## Architecture Overview

### Data Flow
```
User Request (Claude Web)
    ↓
MCP Server (Agentic) - generate_slide_from_library()
    ↓
Slide Library Indexer ──→ Find matching slides (CODE)
    ↓
Variant Selector (AI TOOL CALL) ──→ Pick best layout
    ↓
Template Processor (CODE) ──→ Extract static vs variable
    ↓
Content Replacer (CODE + AI TOOL CALL) ──→ Fill variables
    ↓
Theme Normalizer (CODE) ──→ Apply consistent colors/fonts
    ↓
JSON Package ──→ {slide_structure, images, metadata, variants}
    ↓
Web Editor (Apple UI) ──→ User refines & cycles variants
    ↓
PptxGenJS Export ──→ Final PowerPoint file
```

### AI vs Code Division

**CODE handles** (deterministic):
- Directory scanning and indexing
- File parsing and metadata extraction
- Component counting and layout detection
- Variable pattern matching (regex)
- Content replacement (string substitution)
- Theme application (color/font normalization)

**AI handles** (decisions only via tool calls):
- Slide variant selection from candidates
- Content-to-placeholder mapping
- Ambiguity resolution

---

## Component 1: Slide Library Indexer

**Purpose**: Build searchable index of all 2,506 slides using deterministic code

**Implementation**:
```python
# slide_library_indexer.py
class SlideLibraryIndexer:
    def build_index(self, library_path: Path) -> dict:
        """Scan library and create index.json"""

        index = {
            "slides": [],
            "variant_groups": {},
            "metadata": {
                "total_slides": 0,
                "last_updated": datetime.now().isoformat(),
                "library_path": str(library_path)
            }
        }

        # Scan all .pptx files
        for pptx_file in library_path.rglob("*.pptx"):
            slide_data = self._index_slide(pptx_file)
            index["slides"].append(slide_data)

        # Group variants by directory + structure similarity
        index["variant_groups"] = self._group_variants(index["slides"])

        return index

    def _index_slide(self, pptx_path: Path) -> dict:
        """Extract metadata from slide"""

        # Parse directory structure
        parts = pptx_path.relative_to(self.library_path).parts
        category = parts[0] if len(parts) > 0 else "Unclassified"
        subcategory = parts[1] if len(parts) > 1 else None
        use_case = parts[2] if len(parts) > 2 else None

        # Parse filename: "Bank 4 - S012 - 2026-01-24.pptx"
        filename = pptx_path.stem
        bank_match = re.search(r'Bank (\d+)', filename)
        slide_match = re.search(r'S(\d+)', filename)

        # Load extracted package (if exists)
        package_dir = self._get_package_dir(pptx_path)
        manifest = self._load_manifest(package_dir)

        return {
            "id": self._generate_id(pptx_path),
            "file_path": str(pptx_path),
            "package_dir": str(package_dir) if package_dir else None,
            "category": category,
            "subcategory": subcategory,
            "use_case": use_case,
            "bank": int(bank_match.group(1)) if bank_match else None,
            "slide_number": slide_match.group(1) if slide_match else None,
            "components": manifest.get("component_count", 0),
            "images": manifest.get("image_count", 0),
            "text_density": self._calculate_text_density(manifest),
            "layout_type": self._detect_layout(manifest),
            "has_charts": self._has_charts(manifest),
            "has_tables": self._has_tables(manifest),
        }

    def _calculate_text_density(self, manifest: dict) -> str:
        """Classify as minimal, medium, high based on component count"""
        components = manifest.get("component_count", 0)
        if components <= 5:
            return "minimal"
        elif components <= 20:
            return "medium"
        else:
            return "high"

    def _detect_layout(self, manifest: dict) -> str:
        """Detect layout pattern from component names/positions"""
        # Look at component structure in slide_structure.json
        structure = self._load_structure(manifest.get("structure_file"))

        # Check for numbered sections (1, 2, 3, 4)
        has_numbers = any(
            comp.get("text", "").strip() in ["1", "2", "3", "4"]
            for comp in structure.get("components", [])
        )
        if has_numbers:
            return "numbered_sections"

        # Check for bullet points
        has_bullets = any(
            "bullet" in comp.get("name", "").lower()
            for comp in structure.get("components", [])
        )
        if has_bullets:
            return "bullets"

        # Check for two-column layout
        components = structure.get("components", [])
        left_col = sum(1 for c in components if c.get("left_inches", 0) < 6)
        right_col = sum(1 for c in components if c.get("left_inches", 0) >= 6)
        if left_col > 0 and right_col > 0:
            return "two_column"

        return "custom"

    def _group_variants(self, slides: list) -> dict:
        """Group slides by use_case + similar structure"""
        groups = {}

        for slide in slides:
            # Group key: use_case or subcategory
            key = slide.get("use_case") or slide.get("subcategory") or "other"

            if key not in groups:
                groups[key] = {
                    "variants": [],
                    "range": {
                        "components": [float('inf'), 0],
                        "images": [float('inf'), 0],
                        "text_density": set()
                    }
                }

            groups[key]["variants"].append(slide["id"])

            # Update ranges
            comp = slide.get("components", 0)
            groups[key]["range"]["components"][0] = min(groups[key]["range"]["components"][0], comp)
            groups[key]["range"]["components"][1] = max(groups[key]["range"]["components"][1], comp)

            img = slide.get("images", 0)
            groups[key]["range"]["images"][0] = min(groups[key]["range"]["images"][0], img)
            groups[key]["range"]["images"][1] = max(groups[key]["range"]["images"][1], img)

            groups[key]["range"]["text_density"].add(slide.get("text_density", "medium"))

        # Convert sets to lists
        for group in groups.values():
            group["range"]["text_density"] = list(group["range"]["text_density"])

        return groups

    def search(self, query: str, filters: dict = None) -> list:
        """Search index for matching slides"""
        # Simple keyword search in category/use_case
        # Returns list of candidate slides
        pass
```

**Output**: `slide_library_index.json` (cached, rebuilt weekly)

---

## Component 2: Variable Detector

**Purpose**: Identify static vs variable text using regex patterns

**Implementation**:
```python
# variable_detector.py
class VariableDetector:
    STATIC_PATTERNS = [
        r'^(Foundever|™|Confidential)',      # Branding
        r'^\d+$',                              # Section numbers (1, 2, 3, 4)
        r'^(Compliance|Quality|Security):',   # Category labels
        r'(Monitoring|Analysis|Strategy)$',   # Common endings
    ]

    VARIABLE_PATTERNS = [
        (r'\b(Bank|Client|Company)\s+\d+', 'client_name'),
        (r'\b(Top|Bottom)\s+\d+', 'ranking'),
        (r'\d{4}', 'year'),
        (r'\b([A-Z][a-z]+ ){1,2}[A-Z][a-z]+', 'proper_name'),
        (r'\d+%', 'percentage'),
        (r'\$[\d,]+', 'currency'),
    ]

    def analyze_slide(self, slide_package: dict) -> dict:
        """Mark static vs variable components"""

        slide_with_vars = copy.deepcopy(slide_package)

        for component in slide_with_vars.get("components", []):
            if component.get("content_type") != "text":
                component["is_static"] = True
                continue

            text = component.get("text", "")

            # Check if static
            is_static = any(
                re.search(pattern, text)
                for pattern in self.STATIC_PATTERNS
            )

            if is_static:
                component["is_static"] = True
                component["variables"] = []
            else:
                component["is_static"] = False
                component["variables"] = self._extract_variables(text)

        return slide_with_vars

    def _extract_variables(self, text: str) -> list:
        """Find all variables in text with types"""
        variables = []

        for pattern, var_type in self.VARIABLE_PATTERNS:
            matches = re.finditer(pattern, text)
            for match in matches:
                variables.append({
                    "value": match.group(0),
                    "type": var_type,
                    "start": match.start(),
                    "end": match.end()
                })

        return variables
```

---

## Component 3: Content Mapper & Replacer

**Purpose**: Map user content to slide placeholders and perform replacement

**Implementation**:
```python
# content_mapper.py
class ContentMapper:
    def __init__(self, ai_client):
        self.ai_client = ai_client

    def map_content(
        self,
        slide_structure: dict,
        user_content: dict
    ) -> dict:
        """Use AI tool call to map content to placeholders"""

        # Extract placeholders from slide
        placeholders = self._extract_placeholders(slide_structure)

        # AI tool call for mapping decision
        mapping = self.ai_client.call_tool(
            'map_content_to_placeholders',
            {
                'slide_placeholders': placeholders,
                'user_content': user_content,
                'slide_layout': slide_structure.get('layout_type')
            }
        )

        return mapping

    def _extract_placeholders(self, slide_structure: dict) -> dict:
        """Extract editable placeholders from slide"""
        placeholders = {}

        for idx, component in enumerate(slide_structure.get("components", [])):
            if component.get("is_static"):
                continue

            if component.get("content_type") == "text":
                # Create placeholder ID
                placeholder_id = f"text_{idx}"

                # Determine placeholder type from context
                text = component.get("text", "")
                if len(component.get("paragraphs", [])) > 3:
                    placeholder_type = "bullets"
                elif ":" in text:
                    placeholder_type = "label_value"
                else:
                    placeholder_type = "text"

                placeholders[placeholder_id] = {
                    "type": placeholder_type,
                    "current_value": text,
                    "component_index": idx,
                    "variables": component.get("variables", [])
                }

        return placeholders


# content_replacer.py
class ContentReplacer:
    def apply_mapping(
        self,
        slide_structure: dict,
        mapping: dict,
        theme: dict = None
    ) -> dict:
        """Replace variables with mapped content"""

        result = copy.deepcopy(slide_structure)

        for placeholder_id, new_content in mapping.items():
            component_idx = int(placeholder_id.split("_")[1])
            component = result["components"][component_idx]

            # Replace text
            component["text"] = new_content.get("text", component["text"])

            # Update paragraphs if provided
            if "paragraphs" in new_content:
                component["paragraphs"] = new_content["paragraphs"]

            # Apply theme overrides
            if theme:
                self._apply_theme(component, theme)

        return result

    def _apply_theme(self, component: dict, theme: dict):
        """Apply color/font theme to component"""

        primary_color = theme.get("primary_color", "0066CC")
        font = theme.get("font", "Arial")

        # Apply to all runs in all paragraphs
        for paragraph in component.get("paragraphs", []):
            for run in paragraph.get("runs", []):
                # Override color if it matches old theme
                if run.get("color") in ["2459E2", "0066CC"]:
                    run["color"] = primary_color

                # Override font
                if run.get("font_name"):
                    run["font_name"] = font
```

---

## Component 4: MCP Integration

**New Tool**: `generate_slide_from_library`

**Implementation**:
```python
# In mcp_server_agentic.py

from slide_library_indexer import SlideLibraryIndexer
from variable_detector import VariableDetector
from content_mapper import ContentMapper
from content_replacer import ContentReplacer

# Initialize on startup
indexer = SlideLibraryIndexer(BASE_DIR / "Slide Library")
detector = VariableDetector()
mapper = ContentMapper(ai_client=perplexity_client)
replacer = ContentReplacer()

# Load or build index
index_path = BASE_DIR / "slide_library_index.json"
if index_path.exists():
    slide_index = json.load(open(index_path))
else:
    slide_index = indexer.build_index()
    json.dump(slide_index, open(index_path, 'w'), indent=2)


@mcp.tool()
async def generate_slide_from_library(
    topic: str,
    content: dict,
    theme: dict = None
) -> dict:
    """
    Generate slide from library with minimal AI.

    Args:
        topic: Slide topic (e.g., "compliance monitoring", "executive summary")
        content: User content to fill {title, bullets, etc.}
        theme: Optional theme override {primary_color, font}

    Returns:
        {
            slide_json: Complete slide structure for web editor,
            variant_alternatives: List of other variant IDs,
            images_base64: Base64-encoded images,
            editable_components: Component indices user can edit
        }
    """

    # 1. CODE: Find matching slides
    candidates = indexer.search(topic)

    if not candidates:
        raise ValueError(f"No slides found for topic: {topic}")

    # 2. AI TOOL CALL: Select best variant
    selected = await ai_client.call_tool(
        'select_best_slide_variant',
        {
            'topic': topic,
            'candidates': [
                {
                    'id': c['id'],
                    'layout_type': c['layout_type'],
                    'components': c['components'],
                    'images': c['images'],
                    'text_density': c['text_density']
                }
                for c in candidates
            ],
            'user_content': content
        }
    )

    # 3. CODE: Load slide package
    selected_slide = next(s for s in candidates if s['id'] == selected['slide_id'])
    package_dir = Path(selected_slide['package_dir'])

    slide_structure = json.load(open(package_dir / "slide_structure.json"))
    manifest = json.load(open(package_dir / "package_manifest.json"))

    # 4. CODE: Detect variables
    slide_with_vars = detector.analyze_slide(slide_structure)

    # 5. AI TOOL CALL: Map content to placeholders
    mapping = await mapper.map_content(slide_with_vars, content)

    # 6. CODE: Apply mapping and theme
    final_slide = replacer.apply_mapping(
        slide_with_vars,
        mapping,
        theme or {"primary_color": "0066CC", "font": "Arial"}
    )

    # 7. CODE: Load images as base64
    images_base64 = {}
    for img_info in manifest.get("images", []):
        img_path = package_dir / img_info["file_path"]
        if img_path.exists():
            with open(img_path, 'rb') as f:
                images_base64[img_info["component_index"]] = base64.b64encode(f.read()).decode()

    # 8. Get variant alternatives
    variant_group = selected_slide.get("use_case") or selected_slide.get("subcategory")
    variant_ids = slide_index["variant_groups"].get(variant_group, {}).get("variants", [])
    variant_alternatives = [v for v in variant_ids if v != selected['slide_id']]

    # 9. Identify editable components
    editable_components = [
        idx for idx, comp in enumerate(final_slide["components"])
        if not comp.get("is_static", False)
    ]

    return {
        "slide_json": final_slide,
        "variant_alternatives": variant_alternatives[:4],  # Top 4 alternatives
        "images_base64": images_base64,
        "editable_components": editable_components,
        "metadata": {
            "source_slide": selected_slide["file_path"],
            "layout_type": selected_slide["layout_type"],
            "original_bank": selected_slide.get("bank"),
        }
    }
```

---

## Component 5: Web Editor (Apple Design)

**UI Principles**:
- **Clarity**: Large slide preview dominates, controls minimal
- **Deference**: UI fades to background, slide is hero
- **Depth**: Subtle shadows, layered hierarchy
- **Simplicity**: One primary action per view
- **Consistency**: Familiar gestures (swipe for variants)

**Key Features**:
1. **Full-screen slide preview** - 16:9 ratio, centered
2. **Variant carousel** - Swipe left/right to cycle variants
3. **Inline editing** - Click text to edit directly
4. **Minimal chrome** - Controls appear on hover
5. **Export button** - Single action: "Download PowerPoint"

**Color Palette** (Apple-inspired):
- Background: #FAFAFA (near-white)
- Primary: Foundever Blue (#0066CC)
- Text: #1D1D1F (near-black)
- Secondary: #86868B (gray)
- Borders: 1px solid rgba(0,0,0,0.1)

**Typography**:
- SF Pro Display (or Inter as fallback)
- Slide content: Foundever Sans

---

## AI Tool Definitions

**Tool 1**: `select_best_slide_variant`
```json
{
  "name": "select_best_slide_variant",
  "description": "Analyze user content and select the best-matching slide variant from candidates",
  "parameters": {
    "topic": "string - slide topic",
    "candidates": "array - list of candidate slides with metadata",
    "user_content": "object - user's content to be placed"
  },
  "returns": {
    "slide_id": "string - selected slide ID",
    "reasoning": "string - why this variant was chosen"
  }
}
```

**Tool 2**: `map_content_to_placeholders`
```json
{
  "name": "map_content_to_placeholders",
  "description": "Map user content to slide placeholders intelligently",
  "parameters": {
    "slide_placeholders": "object - available placeholders {id: {type, current_value}}",
    "user_content": "object - user's content",
    "slide_layout": "string - layout type"
  },
  "returns": {
    "mapping": "object - {placeholder_id: {text, paragraphs}}"
  }
}
```

---

## Implementation Phases

### Phase 1: Foundation (Week 1)
- [ ] Build SlideLibraryIndexer
- [ ] Index all 2,506 slides → `slide_library_index.json`
- [ ] Test: Search for "compliance" returns 4+ variants

### Phase 2: Variable Detection (Week 1-2)
- [ ] Implement VariableDetector with regex patterns
- [ ] Test on extracted Compliance & QA slides
- [ ] Validate: Static components preserved, variables marked

### Phase 3: Content Mapping (Week 2)
- [ ] Implement ContentMapper with Perplexity API
- [ ] Create AI tool definitions
- [ ] Test mapping quality on 10 sample slides

### Phase 4: MCP Integration (Week 2-3)
- [ ] Add `generate_slide_from_library` tool to MCP server
- [ ] Wire up indexer → detector → mapper → replacer pipeline
- [ ] Test end-to-end: Claude request → slide JSON output

### Phase 5: Web Editor Enhancement (Week 3-4)
- [ ] Redesign UI with Apple principles
- [ ] Add variant carousel (swipe to cycle)
- [ ] Add inline editing for text components
- [ ] Add image rendering from base64
- [ ] Test: Load generated slide, cycle variants, export

### Phase 6: Testing & Refinement (Week 4)
- [ ] Test with 50 different slide requests
- [ ] Measure quality: layout preservation, content accuracy
- [ ] Performance: < 2s per slide generation
- [ ] User testing: Can non-technical user create deck?

---

## Success Metrics

**Quality**:
- 95%+ layout fidelity (matches original slide structure)
- 90%+ variable replacement accuracy
- All images preserved and positioned correctly

**Performance**:
- < 2 seconds per slide generation
- Index rebuild: < 5 minutes for 2,506 slides
- Web editor: 60fps rendering

**Usability** (Apple standard):
- User can create first slide in < 30 seconds
- Variant cycling feels instant (< 100ms)
- Export to PowerPoint works on first try

---

## Technical Stack

**Backend (Python)**:
- Slide Library Indexer (new)
- Variable Detector (new)
- Content Mapper (new, uses Perplexity API)
- Content Replacer (new)
- MCP Server (extended)
- slide_package_extractor.py (existing)

**Frontend (TypeScript/React)**:
- Slide Editor (enhanced with Apple UI)
- PptxGenerator (existing)
- Image rendering (new)
- Variant carousel (new)

**AI**:
- Perplexity GPT-120B (for selection & mapping decisions only)
- Tool calling interface

**Data**:
- Slide Library: 2,506 slides organized by category
- slide_library_index.json: Cached index
- Extracted packages: Pre-processed slide data

---

## Risk Mitigation

**Risk**: AI selects wrong variant
**Mitigation**: Return top 4 alternatives, user can cycle

**Risk**: Variable detection misses placeholders
**Mitigation**: Mark all non-static text as editable, user can override

**Risk**: Theme normalization breaks visual design
**Mitigation**: Theme application is optional, can disable per slide

**Risk**: Image positioning incorrect
**Mitigation**: Use exact coordinates from extracted package

**Risk**: Export quality doesn't match preview
**Mitigation**: PptxGenJS uses same data structure as preview renderer

---

## Future Enhancements

1. **Slide Merging** - Combine Compliance + Quality into one slide
2. **SmartArt Support** - Handle complex SmartArt objects (Phase 3)
3. **Multi-slide generation** - Generate full decks from outline
4. **Custom branding** - User-specific themes saved per workspace
5. **Collaborative editing** - Multiple users refining deck simultaneously

---

## Conclusion

This design enables users to create professional PowerPoint slides by leveraging the existing 2,506-slide Foundever library with minimal AI involvement. The system prioritizes:

1. **Reuse over generation** - Pull from library first
2. **Code over AI** - Deterministic logic wherever possible
3. **User control** - Variant cycling, inline editing
4. **Quality** - Exact layout/image preservation from library
5. **Speed** - < 2s per slide, instant previews

The result: A PowerPoint generation system that feels like Apple software - intuitive, fast, and just works.
