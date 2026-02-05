# tldraw Integration Plan for Slide Generation

**Date**: 2026-02-05
**Phase**: Future Enhancement
**Status**: Exploration & Design

---

## Overview

Integration of tldraw's infinite canvas and "make-real" technology into the Document Skills MCP slide generation system. This will enable sketch-to-slide workflows where users draw layouts and the system generates production-ready PowerPoint slides.

---

## tldraw Ecosystem Analysis

### Key Repositories (by stars)

1. **tldraw** (45,069 stars)
   - Infinite canvas whiteboard SDK
   - TypeScript-based collaboration platform
   - Multiplayer support
   - **Use Case**: Drawing canvas for slide layout sketching

2. **make-real** (5,451 stars)
   - "Draw a ui and make it real"
   - UI generation from sketches
   - **Use Case**: Convert sketch to slide structure
   - **Critical for our integration**

3. **signia** (976 stars)
   - Reactive signals library
   - State management
   - **Use Case**: Real-time updates during sketch-to-slide conversion

4. **tldraw-sync-cloudflare** (109 stars)
   - Multiplayer synchronization
   - **Use Case**: Collaborative slide design sessions

5. **Templates**:
   - nextjs-template (40 stars)
   - vite-template (28 stars)
   - **Use Case**: Starting point for integration UI

---

## Integration Architecture

### Phase 3: Sketch-to-Slide Engine

```
┌─────────────────────────────────────────────────────────────┐
│  User Interface (tldraw canvas)                              │
│  - Draw slide layout                                         │
│  - Sketch components (text boxes, shapes, images)            │
│  - Annotate with content                                     │
└─────────────────┬───────────────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────────────────┐
│  make-real Adapter                                           │
│  - Parse tldraw sketch data                                  │
│  - Extract component positioning                             │
│  - Identify component types (text/shape/image)               │
│  - Extract content annotations                               │
└─────────────────┬───────────────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────────────────┐
│  Phase 0: Component Matcher                                  │
│  - Match sketched components to library                      │
│  - Find similar patterns (visual_hash lookup)                │
│  - Reuse UNIVERSAL/SLIDE_TYPE_SPECIFIC components            │
└─────────────────┬───────────────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────────────────┐
│  Phase 2: Template Renderer                                  │
│  - Apply matched components                                  │
│  - Use slide strategies (Title/Bullets/Comparison/Data)      │
│  - Apply Foundever theme                                     │
└─────────────────┬───────────────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────────────────┐
│  Output: PowerPoint Slide (.pptx)                            │
│  - 90% visual fidelity to sketch                             │
│  - Production-ready formatting                               │
└─────────────────────────────────────────────────────────────┘
```

---

## Implementation Stages

### Stage 1: Proof of Concept (1-2 weeks)

**Goal**: Basic sketch recognition

**Tasks**:
1. Set up tldraw canvas in Next.js/Vite
2. Capture sketch data (shapes, positions, labels)
3. Simple component detection (rectangle = text box, circle = logo)
4. Export to JSON structure

**Deliverable**: Web UI that converts simple sketch to JSON

---

### Stage 2: make-real Integration (2-3 weeks)

**Goal**: AI-powered sketch interpretation

**Tasks**:
1. Study make-real source code
2. Integrate make-real's sketch parser
3. Train/adapt for slide components vs. UI components
4. Handle text annotations in sketches
5. Recognize common slide patterns (title, bullets, comparison)

**Deliverable**: Sketch-to-structure converter

---

### Stage 3: Component Library Bridge (1-2 weeks)

**Goal**: Connect to Phase 0 component library

**Tasks**:
1. Create adapter between tldraw shapes and Phase 0 components
2. Visual similarity matching (sketch shape → library component)
3. Positioning translation (canvas coords → slide coords)
4. Size/proportion mapping

**Deliverable**: Sketch components matched to library

---

### Stage 4: Template Engine Integration (1-2 weeks)

**Goal**: Generate actual slides from sketches

**Tasks**:
1. Connect to Phase 2 templating system
2. Map sketch patterns to slide strategies
3. Apply Foundever theme automatically
4. Generate PowerPoint output
5. Validate 90% fidelity to sketch

**Deliverable**: End-to-end sketch-to-PPTX pipeline

---

### Stage 5: Collaborative Features (2-3 weeks)

**Goal**: Multi-user slide design

**Tasks**:
1. Integrate tldraw-sync for multiplayer
2. Real-time collaboration on slide sketches
3. Comment/feedback system
4. Version control for sketches
5. Export history

**Deliverable**: Collaborative slide design platform

---

## Technical Stack

### Frontend
- **Framework**: Next.js 14+ (using nextjs-template)
- **Canvas**: tldraw SDK
- **State**: signia (reactive signals)
- **Styling**: Tailwind CSS
- **Multiplayer**: tldraw-sync-cloudflare

### Backend (MCP Integration)
- **Language**: Python 3.11+
- **Framework**: FastAPI (existing MCP server)
- **AI Models**:
  - llava:7b - Sketch image analysis
  - qwen2.5:7b - Component classification
  - gpt-oss:120b-analytics - Complex layout reasoning

### Data Flow
- **Input**: tldraw JSON + canvas PNG
- **Processing**: Phase 0 + Phase 2 pipeline
- **Output**: PowerPoint .pptx file

---

## Integration Points

### With Phase 0 (Slide Decomposition Engine)

**tldraw → Phase 0 Bridge**:
```python
class TldrawAdapter:
    def parse_sketch(self, tldraw_data: dict) -> List[ComponentMetadata]:
        """Convert tldraw shapes to Phase 0 components"""
        components = []
        for shape in tldraw_data['shapes']:
            if shape['type'] == 'rectangle':
                # Could be text box or shape
                component = self.detect_component_type(shape)
                components.append(component)
        return components

    def match_to_library(self, sketch_components: List) -> List[str]:
        """Match sketched components to component library"""
        # Use visual similarity + VL model
        matches = []
        for comp in sketch_components:
            visual_hash = compute_visual_hash(comp)
            library_match = db.find_similar_component(visual_hash)
            matches.append(library_match)
        return matches
```

### With Phase 2 (Templating System)

**Sketch Pattern → Slide Strategy**:
```python
class SketchPatternRecognizer:
    def identify_slide_type(self, sketch_layout: dict) -> str:
        """Determine slide strategy from sketch pattern"""

        # Title slide: large centered text at top
        if self.has_centered_title(sketch_layout):
            return "title"

        # Bullet slide: list of text boxes
        elif self.has_vertical_text_list(sketch_layout):
            return "bullets"

        # Comparison: two columns
        elif self.has_two_column_layout(sketch_layout):
            return "comparison"

        # Data viz: chart/graph shapes
        elif self.has_chart_elements(sketch_layout):
            return "data_visualization"

        return "content"  # default
```

---

## Use Cases

### 1. Rapid Prototyping
**User**: Sales team creating client deck
**Workflow**:
1. Open tldraw canvas
2. Sketch 5 slides: title, problem, solution, benefits, CTA
3. Annotate with bullet points
4. Click "Generate Deck"
5. Receive production-ready PowerPoint in 30 seconds

### 2. Collaborative Design
**User**: Design team reviewing slide layouts
**Workflow**:
1. Open shared tldraw session
2. Sketch alternative layouts for key slides
3. Team comments on sketches in real-time
4. Vote on preferred layouts
5. Generate final deck from winning sketches

### 3. Component Discovery
**User**: Content creator exploring slide library
**Workflow**:
1. Sketch desired component (e.g., "comparison table")
2. System searches component library for matches
3. Shows 5 similar components from existing slides
4. User selects best match
5. System generates slide using selected component

### 4. AI-Assisted Design
**User**: Non-designer creating slide
**Workflow**:
1. Describe slide verbally: "I need a slide showing our 3 key differentiators"
2. AI generates rough sketch on tldraw canvas
3. User refines sketch (move boxes, adjust sizes)
4. System generates polished slide
5. User exports to PowerPoint

---

## Technical Challenges

### Challenge 1: Sketch Ambiguity
**Problem**: Hand-drawn sketches are imprecise
**Solution**:
- VL model (llava:7b) analyzes sketch intent
- Fuzzy matching for component similarity
- User confirmation step before generation

### Challenge 2: Component Mapping
**Problem**: Sketch shapes don't directly map to PowerPoint components
**Solution**:
- Build shape → component classifier
- Train on existing Slide Library (2,506 slides)
- Use Phase 0 component library for reference

### Challenge 3: Positioning Accuracy
**Problem**: Canvas coordinates ≠ Slide coordinates
**Solution**:
- Normalize to relative positions (%)
- Use Phase 0 pattern database for layout rules
- Apply grid snapping for alignment

### Challenge 4: Content Extraction
**Problem**: Extracting text from sketch annotations
**Solution**:
- OCR on canvas PNG exports
- Structured text input alongside sketch
- Voice-to-text for annotations

---

## Data Requirements

### Training Data for VL Model

**Sketch → Component Pairs**:
- 1,000+ hand-drawn sketches
- Labeled with target component types
- Paired with actual PowerPoint slides

**Sources**:
- Foundever Slide Library (2,506 slides)
- Manual sketch creation
- Synthetic sketch generation

### Pattern Database

**Layout Patterns**:
- Title position patterns
- Bullet list patterns
- Comparison table patterns
- Chart/graph patterns

**Source**: Phase 0 component library

---

## Success Metrics

### Performance
- **Sketch Recognition Accuracy**: 85%+ correct component type detection
- **Layout Fidelity**: 90%+ match between sketch and generated slide
- **Speed**: < 10 seconds from sketch to PowerPoint
- **Component Match Rate**: 80%+ sketches matched to library components

### User Experience
- **Ease of Use**: Non-designers can create slides in < 5 minutes
- **Satisfaction**: 4.5/5 user rating
- **Adoption**: 50%+ of slides created via sketch workflow within 3 months

---

## Risks & Mitigations

### Risk 1: tldraw API Changes
**Impact**: High
**Mitigation**:
- Lock to stable tldraw version
- Create abstraction layer
- Monitor tldraw GitHub for breaking changes

### Risk 2: make-real License
**Impact**: Medium
**Mitigation**:
- Review AGPL v3.0 license requirements
- Consider alternative sketch parsers
- Build custom sketch recognizer if needed

### Risk 3: VL Model Performance
**Impact**: Medium
**Mitigation**:
- Test llava:7b on slide sketches early
- Fall back to rule-based detection
- Collect training data for fine-tuning

---

## Integration Timeline

### Phase 3.0: Foundation (Month 1)
- [ ] Set up tldraw in Next.js
- [ ] Basic shape recognition
- [ ] JSON export

### Phase 3.1: Intelligence (Month 2)
- [ ] Integrate make-real
- [ ] VL model for sketch analysis
- [ ] Component library matching

### Phase 3.2: Generation (Month 3)
- [ ] Connect to Phase 2 templates
- [ ] End-to-end sketch-to-PPTX
- [ ] 90% fidelity validation

### Phase 3.3: Collaboration (Month 4)
- [ ] Multiplayer sketching
- [ ] Real-time generation
- [ ] Version control

### Phase 3.4: Polish (Month 5)
- [ ] UI/UX refinement
- [ ] Performance optimization
- [ ] User documentation
- [ ] Training materials

---

## Technical Proof of Concept

### POC 1: tldraw Basic Integration

```typescript
// next.js app with tldraw
import { Tldraw } from '@tldraw/tldraw'
import '@tldraw/tldraw/tldraw.css'

export default function SketchCanvas() {
  const handleExport = async () => {
    const snapshot = editor.store.getSnapshot()

    // Send to MCP backend
    const response = await fetch('/api/sketch-to-slide', {
      method: 'POST',
      body: JSON.stringify(snapshot)
    })

    const pptxBlob = await response.blob()
    downloadPPTX(pptxBlob)
  }

  return (
    <div style={{ position: 'fixed', inset: 0 }}>
      <Tldraw>
        <button onClick={handleExport}>
          Generate PowerPoint
        </button>
      </Tldraw>
    </div>
  )
}
```

### POC 2: MCP Backend Endpoint

```python
from fastapi import FastAPI, UploadFile
from templating_system.extraction import ExtractionPipeline
from templating_system.strategies import SlideStrategyFactory

app = FastAPI()

@app.post("/api/sketch-to-slide")
async def sketch_to_slide(tldraw_data: dict):
    """Convert tldraw sketch to PowerPoint slide"""

    # Parse sketch
    adapter = TldrawAdapter()
    components = adapter.parse_sketch(tldraw_data)

    # Match to component library
    matches = adapter.match_to_library(components)

    # Detect slide type
    recognizer = SketchPatternRecognizer()
    slide_type = recognizer.identify_slide_type(tldraw_data)

    # Generate slide
    strategy = SlideStrategyFactory.get_strategy(slide_type)
    slide = strategy.generate(components, theme=FOUNDEVER_THEME)

    # Export to PowerPoint
    pptx_path = export_to_pptx(slide)

    return FileResponse(pptx_path)
```

---

## Next Steps

1. **Research Phase** (This Week):
   - Deep dive into make-real source code
   - Test tldraw with slide sketches
   - Evaluate llava:7b for sketch analysis

2. **POC Development** (Next 2 Weeks):
   - Build minimal tldraw → JSON pipeline
   - Create basic shape recognizer
   - Test with 10 sample sketches

3. **Validation** (Week 4):
   - User testing with sales team
   - Measure sketch-to-slide accuracy
   - Gather feedback on workflow

4. **Decision Point** (Week 5):
   - Go/No-Go on full integration
   - Prioritize features based on feedback
   - Finalize architecture design

---

## Resources

### Documentation
- tldraw docs: https://tldraw.dev
- make-real repo: https://github.com/tldraw/make-real
- signia docs: https://signia.tldraw.dev

### Example Projects
- make-real-starter: Template for UI generation
- tldraw examples: https://github.com/tldraw/tldraw/tree/main/apps/examples

### Research Papers
- Sketch-to-UI research
- Layout recognition in sketches
- Visual similarity for component matching

---

## Open Questions

1. How accurate is make-real at recognizing slide components vs. UI components?
2. Can llava:7b differentiate between sketch types (freehand vs. precise)?
3. What's the best UX for text annotation in sketches?
4. Should we support voice commands alongside sketching?
5. How do we handle complex diagrams and flowcharts?

---

**Status**: Ready for research phase and POC development

**Dependencies**:
- Phase 0 complete (VL model integrated)
- Phase 2 complete (templating system working)
- GPU available for llava:7b

**Contact**: Ready to proceed when directed
