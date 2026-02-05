"""
Image+Text Slide Strategy

Generates slides combining images with text content. Supports various layouts
for case studies, product showcases, process diagrams, and visual storytelling.
"""

from typing import Dict, Any, Optional, List
from .base_strategy import SlideGenerationStrategy
from ..core import (
    SlideLayout, ContentItem, ContentType, Theme,
    FOUNDEVER_THEME
)


class ImageTextSlideStrategy(SlideGenerationStrategy):
    """Generate slides with images and text combinations."""

    VARIANTS = ['image_left', 'image_right', 'image_top', 'image_bottom', 'side_by_side']

    def __init__(self):
        super().__init__()

    def generate(self, content: Dict[str, Any], theme: Optional[Theme] = None) -> SlideLayout:
        """
        Generate image+text slide from content.

        Args:
            content: Dictionary with keys:
                - title: Slide title
                - image_url: Path to image file
                - text: Main text content (optional)
                - bullets: List of bullet points (optional)
                - caption: Image caption (optional)
                - variant: Layout variant (default: 'image_left')

            theme: Optional theme override

        Returns:
            SlideLayout for image+text slide
        """
        theme = self._get_theme(theme)
        variant = content.get('variant', 'image_left')

        if variant == 'image_left':
            return self._generate_image_left(content, theme)
        elif variant == 'image_right':
            return self._generate_image_right(content, theme)
        elif variant == 'image_top':
            return self._generate_image_top(content, theme)
        elif variant == 'image_bottom':
            return self._generate_image_bottom(content, theme)
        elif variant == 'side_by_side':
            return self._generate_side_by_side(content, theme)
        else:
            raise ValueError(f"Unknown variant: {variant}")

    def get_default_template(self, variant: str) -> str:
        """Get template string for variant."""
        templates = {
            'image_left': """{{title}}

Image: {{image_url}}
{{#if caption}}Caption: {{caption}}{{/if}}

{{#if text}}{{text}}{{/if}}
{{#if bullets}}
{{#each bullets}}
• {{this}}
{{/each}}
{{/if}}""",

            'image_right': """{{title}}

{{#if text}}{{text}}{{/if}}
{{#if bullets}}
{{#each bullets}}
• {{this}}
{{/each}}
{{/if}}

Image: {{image_url}}"""
        }
        return templates.get(variant, templates['image_left'])

    def _generate_image_left(self, content: Dict[str, Any], theme: Theme) -> SlideLayout:
        """Generate image left, text right layout (Variant 1 - 50/50 split)."""
        items: List[ContentItem] = []

        # Title (full width)
        items.append(ContentItem(
            type=ContentType.HEADING1,
            name="Title",
            content=content['title'],
            font_name=theme.font_family + " Bold",
            font_size=32,
            font_color=theme.font_color,
            bold=True,
            left=0.5, top=0.5, width=12.33, height=0.8
        ))

        # Image (left side)
        if 'image_url' in content:
            items.append(ContentItem(
                type=ContentType.IMAGE,
                name="Main Image",
                link=content['image_url'],
                left=0.5, top=1.5, width=6.0, height=4.5
            ))

            # Caption (if provided)
            if 'caption' in content and content['caption']:
                items.append(ContentItem(
                    type=ContentType.PARAGRAPH,
                    name="Caption",
                    content=content['caption'],
                    font_name=theme.font_family,
                    font_size=12,
                    font_color=theme.font_color,
                    italic=True,
                    left=0.5, top=6.1, width=6.0, height=0.3
                ))

        # Text content (right side)
        text_top = 1.5
        if 'text' in content and content['text']:
            items.append(ContentItem(
                type=ContentType.PARAGRAPH,
                name="Text",
                content=content['text'],
                font_name=theme.font_family,
                font_size=16,
                left=7.0, top=text_top, width=5.83, height=2.0
            ))
            text_top += 2.2

        # Bullets (right side, below text)
        if 'bullets' in content and content['bullets']:
            items.append(ContentItem(
                type=ContentType.BULLET_LIST,
                name="Bullets",
                content=content['bullets'],
                font_name=theme.font_family,
                font_size=14,
                left=7.0, top=text_top, width=5.83, height=3.5
            ))

        return SlideLayout(
            name="Image+Text Slide - Image Left",
            type="image_text",
            className="image-text-left",
            content=ContentItem(
                type=ContentType.MULTI_COLUMN,
                columns=2,
                content=items
            )
        )

    def _generate_image_right(self, content: Dict[str, Any], theme: Theme) -> SlideLayout:
        """Generate text left, image right layout (Variant 2 - 60/40 split)."""
        items: List[ContentItem] = []

        # Title
        items.append(ContentItem(
            type=ContentType.HEADING1,
            name="Title",
            content=content['title'],
            font_name=theme.font_family + " Bold",
            font_size=32,
            font_color=theme.font_color,
            bold=True,
            left=0.5, top=0.5, width=12.33, height=0.8
        ))

        # Text content (left side - wider)
        text_top = 1.5
        if 'text' in content and content['text']:
            items.append(ContentItem(
                type=ContentType.PARAGRAPH,
                name="Text",
                content=content['text'],
                font_name=theme.font_family,
                font_size=16,
                left=0.5, top=text_top, width=6.5, height=2.0
            ))
            text_top += 2.2

        # Bullets (left side)
        if 'bullets' in content and content['bullets']:
            items.append(ContentItem(
                type=ContentType.BULLET_LIST,
                name="Bullets",
                content=content['bullets'],
                font_name=theme.font_family,
                font_size=14,
                left=0.5, top=text_top, width=6.5, height=3.5
            ))

        # Image (right side - narrower)
        if 'image_url' in content:
            items.append(ContentItem(
                type=ContentType.IMAGE,
                name="Main Image",
                link=content['image_url'],
                left=7.5, top=1.5, width=5.33, height=4.5
            ))

            if 'caption' in content and content['caption']:
                items.append(ContentItem(
                    type=ContentType.PARAGRAPH,
                    name="Caption",
                    content=content['caption'],
                    font_name=theme.font_family,
                    font_size=12,
                    font_color=theme.font_color,
                    italic=True,
                    left=7.5, top=6.1, width=5.33, height=0.3
                ))

        return SlideLayout(
            name="Image+Text Slide - Image Right",
            type="image_text",
            className="image-text-right",
            content=ContentItem(
                type=ContentType.MULTI_COLUMN,
                columns=2,
                content=items
            )
        )

    def _generate_image_top(self, content: Dict[str, Any], theme: Theme) -> SlideLayout:
        """Generate image top, text bottom layout (Variant 3)."""
        items: List[ContentItem] = []

        # Title
        items.append(ContentItem(
            type=ContentType.HEADING1,
            name="Title",
            content=content['title'],
            font_name=theme.font_family + " Bold",
            font_size=32,
            font_color=theme.font_color,
            bold=True,
            left=0.5, top=0.5, width=12.33, height=0.8
        ))

        # Large image (top)
        if 'image_url' in content:
            items.append(ContentItem(
                type=ContentType.IMAGE,
                name="Main Image",
                link=content['image_url'],
                left=0.5, top=1.5, width=12.33, height=3.0
            ))

        # Text content (bottom)
        text_top = 4.7
        if 'text' in content and content['text']:
            items.append(ContentItem(
                type=ContentType.PARAGRAPH,
                name="Text",
                content=content['text'],
                font_name=theme.font_family,
                font_size=14,
                left=0.5, top=text_top, width=12.33, height=1.0
            ))
            text_top += 1.1

        # Bullets (bottom)
        if 'bullets' in content and content['bullets']:
            items.append(ContentItem(
                type=ContentType.BULLET_LIST,
                name="Bullets",
                content=content['bullets'],
                font_name=theme.font_family,
                font_size=14,
                left=0.75, top=text_top, width=11.83, height=1.5
            ))

        return SlideLayout(
            name="Image+Text Slide - Image Top",
            type="image_text",
            className="image-text-top",
            content=ContentItem(
                type=ContentType.COLUMN,
                content=items
            )
        )

    def _generate_image_bottom(self, content: Dict[str, Any], theme: Theme) -> SlideLayout:
        """Generate text top, image bottom layout."""
        items: List[ContentItem] = []

        # Title
        items.append(ContentItem(
            type=ContentType.HEADING1,
            name="Title",
            content=content['title'],
            font_name=theme.font_family + " Bold",
            font_size=32,
            font_color=theme.font_color,
            bold=True,
            left=0.5, top=0.5, width=12.33, height=0.8
        ))

        # Text content (top)
        text_top = 1.5
        if 'text' in content and content['text']:
            items.append(ContentItem(
                type=ContentType.PARAGRAPH,
                name="Text",
                content=content['text'],
                font_name=theme.font_family,
                font_size=16,
                left=0.5, top=text_top, width=12.33, height=1.0
            ))
            text_top += 1.2

        # Bullets (top)
        if 'bullets' in content and content['bullets']:
            items.append(ContentItem(
                type=ContentType.BULLET_LIST,
                name="Bullets",
                content=content['bullets'],
                font_name=theme.font_family,
                font_size=14,
                left=0.75, top=text_top, width=11.83, height=1.5
            ))
            text_top += 1.7

        # Image (bottom)
        if 'image_url' in content:
            items.append(ContentItem(
                type=ContentType.IMAGE,
                name="Main Image",
                link=content['image_url'],
                left=0.5, top=text_top, width=12.33, height=2.5
            ))

        return SlideLayout(
            name="Image+Text Slide - Image Bottom",
            type="image_text",
            className="image-text-bottom",
            content=ContentItem(
                type=ContentType.COLUMN,
                content=items
            )
        )

    def _generate_side_by_side(self, content: Dict[str, Any], theme: Theme) -> SlideLayout:
        """Generate two images side by side with captions."""
        items: List[ContentItem] = []

        # Title
        items.append(ContentItem(
            type=ContentType.HEADING1,
            name="Title",
            content=content['title'],
            font_name=theme.font_family + " Bold",
            font_size=32,
            font_color=theme.font_color,
            bold=True,
            left=0.5, top=0.5, width=12.33, height=0.8
        ))

        # Left image
        if 'image_url' in content:
            items.append(ContentItem(
                type=ContentType.IMAGE,
                name="Image 1",
                link=content['image_url'],
                left=0.5, top=1.5, width=6.0, height=4.0
            ))

            if 'caption' in content:
                items.append(ContentItem(
                    type=ContentType.PARAGRAPH,
                    name="Caption 1",
                    content=content['caption'],
                    font_name=theme.font_family,
                    font_size=12,
                    italic=True,
                    left=0.5, top=5.6, width=6.0, height=0.4
                ))

        # Right image (if second image provided)
        if 'image_url_2' in content:
            items.append(ContentItem(
                type=ContentType.IMAGE,
                name="Image 2",
                link=content['image_url_2'],
                left=6.83, top=1.5, width=6.0, height=4.0
            ))

            if 'caption_2' in content:
                items.append(ContentItem(
                    type=ContentType.PARAGRAPH,
                    name="Caption 2",
                    content=content['caption_2'],
                    font_name=theme.font_family,
                    font_size=12,
                    italic=True,
                    left=6.83, top=5.6, width=6.0, height=0.4
                ))

        return SlideLayout(
            name="Image+Text Slide - Side by Side",
            type="image_text",
            className="image-text-sidebyside",
            content=ContentItem(
                type=ContentType.MULTI_COLUMN,
                columns=2,
                content=items
            )
        )


# Test the image+text slide strategy
if __name__ == "__main__":
    strategy = ImageTextSlideStrategy()

    # Test 1: Image left variant
    print("Test 1: Image left, text right")
    content1 = {
        'title': 'Case Study Results',
        'image_url': '/path/to/image.jpg',
        'caption': 'Before optimization',
        'text': 'Our AI-powered solution delivered remarkable results for Bank 24.',
        'bullets': [
            '40% cost reduction',
            '68x faster processing',
            'Improved customer satisfaction'
        ]
    }
    layout1 = strategy.generate(content1)
    print(f"Layout type: {layout1.type}")
    print(f"Class name: {layout1.className}")
    assert layout1.className == 'image-text-left'
    print("✓ Passed\n")

    # Test 2: Image right variant
    print("Test 2: Text left, image right")
    content2 = {
        'title': 'Solution Architecture',
        'image_url': '/path/to/diagram.png',
        'text': 'The system integrates seamlessly with existing infrastructure.',
        'bullets': ['Cloud-based deployment', 'Secure API integration', 'Real-time processing'],
        'variant': 'image_right'
    }
    layout2 = strategy.generate(content2)
    print(f"Class name: {layout2.className}")
    assert layout2.className == 'image-text-right'
    print("✓ Passed\n")

    # Test 3: Image top variant
    print("Test 3: Image top, text bottom")
    content3 = {
        'title': 'System Overview',
        'image_url': '/path/to/overview.png',
        'text': 'Complete end-to-end solution',
        'bullets': ['Scalable', 'Secure', 'Fast'],
        'variant': 'image_top'
    }
    layout3 = strategy.generate(content3)
    print(f"Class name: {layout3.className}")
    assert layout3.className == 'image-text-top'
    print("✓ Passed\n")

    # Test 4: Side by side variant
    print("Test 4: Two images side by side")
    content4 = {
        'title': 'Before and After Comparison',
        'image_url': '/path/to/before.jpg',
        'caption': 'Before optimization',
        'image_url_2': '/path/to/after.jpg',
        'caption_2': 'After optimization',
        'variant': 'side_by_side'
    }
    layout4 = strategy.generate(content4)
    print(f"Class name: {layout4.className}")
    assert layout4.className == 'image-text-sidebyside'
    print("✓ Passed\n")

    # Test 5: Template rendering
    print("Test 5: Template rendering")
    template = strategy.get_default_template('image_left')
    rendered = strategy.generate_from_template('image_left', content1)
    print(f"Rendered length: {len(rendered)} chars")
    assert 'Case Study Results' in rendered
    assert 'cost reduction' in rendered
    print("✓ Passed\n")

    print("All tests passed! ✓")
