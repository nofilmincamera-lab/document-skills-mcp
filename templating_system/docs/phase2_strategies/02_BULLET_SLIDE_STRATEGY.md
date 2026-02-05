# Bullet Slide Strategy Specification

**Status**: Phase 2 - Strategy Pattern  
**Category**: Content Slide Generation  
**Priority**: High (Most common slide type)  
**Version**: 1.0

---

## Overview

Generates bullet point slides with hierarchical lists, smart formatting, and automatic content organization. The most common slide type in business presentations.

### Key Features
- Multi-level bullet hierarchies (up to 4 levels)
- Smart content fitting and overflow handling
- Two-column layouts for long lists
- Numbered and unnumbered lists
- Icon/emoji support per bullet
- Variable tag integration

---

## Layout Variants

### Variant 1: Single Column Standard
```
+----------------------------------------------------------+
| [Title]                                                  |
|                                                          |
| • First level bullet                                     |
|   - Second level bullet                                  |
|     · Third level bullet                                 |
| • Another first level                                    |
|                                                          |
+----------------------------------------------------------+
```
**When**: 3-7 bullets, standard content

### Variant 2: Two Column
```
+----------------------------------------------------------+
| [Title]                                                  |
|                                                          |
| • Bullet 1            | • Bullet 4                       |
| • Bullet 2            | • Bullet 5                       |
| • Bullet 3            | • Bullet 6                       |
|                       |                                  |
+----------------------------------------------------------+
```
**When**: 6-12 bullets, parallel content

### Variant 3: Icon Bullets
```
+----------------------------------------------------------+
| [Title]                                                  |
|                                                          |
| 🎯 Goal-oriented bullet                                  |
| 💡 Innovation bullet                                     |
| 📊 Data-driven bullet                                    |
|                                                          |
+----------------------------------------------------------+
```
**When**: Visual emphasis, modern presentations

### Variant 4: Numbered List
```
+----------------------------------------------------------+
| [Title]                                                  |
|                                                          |
| 1. First step or point                                   |
| 2. Second step or point                                  |
| 3. Third step or point                                   |
|                                                          |
+----------------------------------------------------------+
```
**When**: Sequential steps, ordered items

### Variant 5: Mixed (Title + Bullets + Image)
```
+----------------------------------------------------------+
| [Title]                                     [Image]      |
|                                             ┌─────┐      |
| • Key bullet point 1                        │     │      |
| • Key bullet point 2                        │ Img │      |
| • Key bullet point 3                        │     │      |
|                                             └─────┘      |
+----------------------------------------------------------+
```
**When**: Supporting visual with key points

---

## Content Structure

### Variable Template
```
Title: {{slide_title}}

{{#each bullet_points}}
{{#if this.icon}}{{this.icon}} {{/if}}{{this.text}}
{{#if this.sub_bullets}}
{{#each this.sub_bullets}}
  - {{this.text}}
{{/each}}
{{/if}}
{{/each}}
```

### IR Definition
```python
BulletSlideLayout = SlideLayout(
    name="Bullet Slide",
    type="bullet",
    content=ContentItem(
        type=ContentType.COLUMN,
        content=[
            ContentItem(
                type=ContentType.HEADING1,
                name="Title",
                content="{{slide_title}}",
                font_name="Foundever Sans Bold",
                font_size=32,
                left=0.5, top=0.5, width=12.33, height=0.8
            ),
            ContentItem(
                type=ContentType.BULLET_LIST,
                name="Bullets",
                content="{{#each bullets}}{{this}}{{/each}}",
                font_name="Foundever Sans",
                font_size=18,
                left=0.75, top=1.5, width=11.83, height=5.0
            )
        ]
    )
)
```

---

## Smart Features

### Auto-Overflow Detection
If bullets exceed slide space:
1. Reduce font size by 2pt (max 3 times)
2. Switch to two-column layout
3. Split across multiple slides

### Bullet Level Rules
- Level 1: • (filled circle), 18-20pt
- Level 2: - (dash), 16-18pt  
- Level 3: · (dot), 14-16pt
- Level 4: ◦ (hollow circle), 14pt

### Content Fitting Algorithm
```python
def fit_bullets(bullets: List[str], available_height: float) -> Layout:
    """Smart fitting with overflow handling."""
    estimated_height = sum(calculate_bullet_height(b) for b in bullets)
    
    if estimated_height <= available_height:
        return single_column_layout(bullets)
    elif len(bullets) <= 12:
        return two_column_layout(bullets)
    else:
        return split_slides(bullets, available_height)
```

---

## Implementation

```python
class BulletSlideStrategy(SlideGenerationStrategy):
    """Generate bullet point slides."""
    
    VARIANTS = ['single', 'two_column', 'icon', 'numbered', 'mixed']
    MAX_BULLETS_SINGLE = 7
    MAX_BULLETS_TWO_COLUMN = 12
    
    def generate(self, content: Dict, theme: Theme) -> SlideLayout:
        """Generate bullet slide from content."""
        bullets = content['bullets']
        variant = self._select_variant(bullets, content)
        
        if variant == 'two_column' and len(bullets) > self.MAX_BULLETS_SINGLE:
            return self._generate_two_column(bullets, content, theme)
        
        return self._generate_single_column(bullets, content, theme)
    
    def _select_variant(self, bullets: List, content: Dict) -> str:
        """Auto-select best variant."""
        if 'variant' in content:
            return content['variant']
        
        if len(bullets) > self.MAX_BULLETS_SINGLE:
            return 'two_column'
        elif all('icon' in b for b in bullets if isinstance(b, dict)):
            return 'icon'
        elif content.get('numbered', False):
            return 'numbered'
        else:
            return 'single'
```

---

## LLM Integration

### Content Generation Prompt
```python
BULLET_GENERATION_PROMPT = """
Generate bullet points for a business presentation slide.

Context:
- Topic: {topic}
- Target Audience: {audience}
- Slide Purpose: {purpose}

Requirements:
- 4-7 clear, concise bullet points
- Each bullet: 10-15 words maximum
- Focus on key insights and actionable items
- Use active voice
- Avoid jargon unless industry-specific

Return JSON:
{{
    "title": "...",
    "bullets": [
        {{"text": "...", "sub_bullets": []}},
        ...
    ]
}}
"""
```

---

## Testing

```python
def test_bullet_slide_single_column():
    strategy = BulletSlideStrategy()
    content = {
        'title': 'Key Benefits',
        'bullets': [
            'Reduce costs by 40%',
            'Improve efficiency 68x',
            'Enhance customer satisfaction'
        ]
    }
    layout = strategy.generate(content, FOUNDEVER_THEME)
    assert layout.type == 'bullet'
    assert len(layout.content.content) == 2  # Title + bullets

def test_bullet_overflow_two_column():
    strategy = BulletSlideStrategy()
    content = {
        'title': 'Comprehensive Benefits',
        'bullets': ['Bullet ' + str(i) for i in range(10)]
    }
    layout = strategy.generate(content, FOUNDEVER_THEME)
    # Should auto-switch to two-column
    assert 'two_column' in layout.className or len(layout.content.content) > 2
```

---

## Performance Targets
- Generation: <80ms
- LLM call (if used): <2s
- Rendering: <400ms

---

## Questions for Review

1. Maximum bullets per slide before splitting?
2. Icon library to support (emoji, custom, Foundever icons)?
3. Should we support bullet animations (appear one-by-one)?
4. Color-coded bullets for categories?
5. Auto-summarization for long bullet text?

---

**Status**: Ready for review and implementation
