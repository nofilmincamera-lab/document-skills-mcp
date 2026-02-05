# Image+Text Slide Strategy Specification

**Status**: Phase 2 - Strategy Pattern  
**Category**: Visual Content Slide  
**Priority**: Medium  
**Version**: 1.0

---

## Overview

Generates slides combining images with text content. Supports various layouts for case studies, product showcases, process diagrams, and visual storytelling.

### Key Features
- Flexible image positioning (left, right, top, bottom, background)
- Text wrapping and alignment
- Multiple images with captions
- Image cropping and scaling
- Variable tag support for dynamic images

---

## Layout Variants

### Variant 1: Image Left, Text Right (50/50)
```
+---------------------------+---------------------------+
| ┌───────────────────┐    | [Title]                  |
| │                   │    |                          |
| │      Image        │    | • Key point 1            |
| │                   │    | • Key point 2            |
| │                   │    | • Key point 3            |
| └───────────────────┘    |                          |
+---------------------------+---------------------------+
```

### Variant 2: Image Right, Text Left (40/60)
```
+----------------------------------+--------------------+
| [Title]                          | ┌────────────┐   |
|                                  | │            │   |
| Content text explaining the      | │   Image    │   |
| concept with supporting details. | │            │   |
| More text here...                | └────────────┘   |
+----------------------------------+--------------------+
```

### Variant 3: Image Top, Text Bottom
```
+----------------------------------------------------------+
| ┌──────────────────────────────────────────────────────┐|
| │                    Large Image                        │|
| │                                                        │|
| └──────────────────────────────────────────────────────┘|
|                                                          |
| [Title]                                                  |
| Supporting text and bullet points below image            |
+----------------------------------------------------------+
```

### Variant 4: Multiple Images with Captions
```
+----------------------------------------------------------+
| [Title]                                                  |
|                                                          |
| ┌───────┐      ┌───────┐      ┌───────┐               |
| │ Img 1 │      │ Img 2 │      │ Img 3 │               |
| └───────┘      └───────┘      └───────┘               |
| Caption 1      Caption 2      Caption 3                 |
+----------------------------------------------------------+
```

### Variant 5: Background Image with Overlay Text
```
+----------------------------------------------------------+
|                  [Full Background Image]                 |
|                                                          |
|              [Title - White with shadow]                 |
|                                                          |
|          • Bullet 1 (high contrast text)                 |
|          • Bullet 2                                      |
+----------------------------------------------------------+
```

---

## Content Structure

### Variable Template
```
Title: {{slide_title}}
Image: {{image_url}}
{{#if image_caption}}Caption: {{image_caption}}{{/if}}

{{#if content_text}}
{{content_text}}
{{/if}}

{{#if bullets}}
{{#each bullets}}
• {{this}}
{{/each}}
{{/if}}
```

### IR Definition
```python
ImageTextSlideLayout = SlideLayout(
    name="Image+Text Slide",
    type="image_text",
    content=ContentItem(
        type=ContentType.MULTI_COLUMN,
        columns=2,
        content=[
            ContentItem(
                type=ContentType.IMAGE,
                name="Main Image",
                link="{{image_url}}",
                alt="{{image_alt}}",
                left=0.5, top=1.0, width=6.0, height=5.5
            ),
            ContentItem(
                type=ContentType.COLUMN,
                content=[
                    ContentItem(
                        type=ContentType.HEADING1,
                        content="{{title}}",
                        font_size=28,
                        left=7.0, top=1.0
                    ),
                    ContentItem(
                        type=ContentType.PARAGRAPH,
                        content="{{description}}",
                        font_size=16,
                        left=7.0, top=2.0
                    )
                ]
            )
        ]
    )
)
```

---

## Image Handling

### Image Sources
1. **URL**: Direct image URLs
2. **Local Path**: File system paths
3. **Database**: Image IDs from asset library
4. **Generated**: AI-generated images (future)

### Image Processing
```python
class ImageProcessor:
    """Handle image loading, resizing, and embedding."""
    
    @staticmethod
    def load_image(source: str) -> Image:
        """Load image from URL or path."""
        if source.startswith('http'):
            response = requests.get(source)
            return Image.open(BytesIO(response.content))
        else:
            return Image.open(source)
    
    @staticmethod
    def fit_to_bounds(image: Image, width: float, height: float) -> Image:
        """Resize image to fit within bounds, preserving aspect ratio."""
        img_ratio = image.width / image.height
        target_ratio = width / height
        
        if img_ratio > target_ratio:
            # Width-constrained
            new_width = width
            new_height = width / img_ratio
        else:
            # Height-constrained
            new_height = height
            new_width = height * img_ratio
        
        return image.resize((int(new_width * 96), int(new_height * 96)))
```

---

## Implementation

```python
class ImageTextSlideStrategy(SlideGenerationStrategy):
    """Generate slides with images and text."""
    
    VARIANTS = ['image_left', 'image_right', 'image_top', 'multiple_images', 'background']
    
    def __init__(self):
        super().__init__()
        self.image_processor = ImageProcessor()
    
    def generate(self, content: Dict, theme: Theme) -> SlideLayout:
        """Generate image+text slide."""
        variant = content.get('variant', 'image_left')
        
        if variant == 'multiple_images':
            return self._generate_multi_image(content, theme)
        elif variant == 'background':
            return self._generate_background_image(content, theme)
        else:
            return self._generate_split_layout(content, theme, variant)
    
    def _generate_split_layout(self, content: Dict, theme: Theme, variant: str):
        """Generate left/right or top/bottom split."""
        image_position = 'left' if 'left' in variant else 'right'
        
        # Calculate positioning
        if image_position == 'left':
            img_left, img_width = 0.5, 6.0
            text_left, text_width = 7.0, 5.83
        else:
            text_left, text_width = 0.5, 6.5
            img_left, img_width = 7.5, 5.33

        # Build layout (pseudocode placeholder)
        layout = SlideLayout(...)  # Implementation details omitted
        return layout
```

---

## LLM Integration

### Image Selection Prompt
```python
IMAGE_SELECTION_PROMPT = """
Select appropriate images for a presentation slide.

Slide Topic: {topic}
Slide Content: {content}
Presentation Context: {context}

Requirements:
- Suggest 1-3 relevant professional images
- Provide search keywords for stock photos
- Consider brand guidelines (professional, modern)
- Avoid clichés

Return JSON:
{{
    "primary_image": {{"keywords": "...", "description": "..."}},
    "alternative_images": [...]
}}
"""
```

---

## Testing

```python
def test_image_left_text_right():
    strategy = ImageTextSlideStrategy()
    content = {
        'title': 'Case Study Results',
        'image_url': '/path/to/image.jpg',
        'text': 'We achieved remarkable results...',
        'variant': 'image_left'
    }
    layout = strategy.generate(content, FOUNDEVER_THEME)
    assert layout.type == 'image_text'
    # Verify image positioning
    image_items = [i for i in layout.content.content if i.type == ContentType.IMAGE]
    assert len(image_items) == 1
    assert image_items[0].left < 7.0  # Left side
```

---

## Performance Targets
- Generation: <120ms (excluding image download)
- Image processing: <300ms per image
- Rendering: <800ms

---

## Questions for Review

1. Maximum image file size to support?
2. Image formats: PNG, JPG, SVG, GIF?
3. Auto-crop or preserve original aspect ratio?
4. Image quality settings (compression)?
5. Support for image galleries/carousels?
6. Integration with Foundever asset library?

---

**Status**: Ready for review and implementation
