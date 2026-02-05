"""
Title Slide Strategy

Generates title/cover slides with multiple layout variants.
Supports branding, logos, and various visual arrangements.
"""

from typing import Dict, Any, Optional, List
from .base_strategy import SlideGenerationStrategy
from ..core import (
    SlideLayout, ContentItem, ContentType, Theme,
    FOUNDEVER_THEME
)


class TitleSlideStrategy(SlideGenerationStrategy):
    """Generate title/cover slides with brand-aware layouts."""

    VARIANTS = ['centered', 'left_image', 'full_background', 'minimalist', 'section_divider']

    def __init__(self):
        super().__init__()

    def generate(self, content: Dict[str, Any], theme: Optional[Theme] = None) -> SlideLayout:
        """
        Generate title slide from content.

        Args:
            content: Dictionary with keys:
                - title: Main title text
                - subtitle: Optional subtitle
                - author: Optional author name
                - date: Optional date
                - variant: Layout variant (default: 'centered')
                - logo_url: Optional logo image path
                - background_image: Optional background image path

            theme: Optional theme override

        Returns:
            SlideLayout for title slide
        """
        theme = self._get_theme(theme)
        variant = content.get('variant', 'centered')

        if variant == 'centered':
            return self._generate_centered(content, theme)
        elif variant == 'left_image':
            return self._generate_left_image(content, theme)
        elif variant == 'full_background':
            return self._generate_full_background(content, theme)
        elif variant == 'minimalist':
            return self._generate_minimalist(content, theme)
        elif variant == 'section_divider':
            return self._generate_section_divider(content, theme)
        else:
            raise ValueError(f"Unknown variant: {variant}")

    def get_default_template(self, variant: str) -> str:
        """Get template string for variant."""
        templates = {
            'centered': """Title: {{title}}
{{#if subtitle}}Subtitle: {{subtitle}}{{/if}}
{{#if date}}Date: {{date}}{{/if}}
{{#if author}}Author: {{author}}{{/if}}""",

            'minimalist': """{{title}}
{{#if subtitle}}{{subtitle}}{{/if}}""",

            'section_divider': """{{section_number}}
{{title}}"""
        }
        return templates.get(variant, templates['centered'])

    def _generate_centered(self, content: Dict[str, Any], theme: Theme) -> SlideLayout:
        """Generate centered title slide (Variant 1)."""
        items: List[ContentItem] = []

        # Logo (if provided)
        if 'logo_url' in content:
            items.append(ContentItem(
                type=ContentType.IMAGE,
                name="Logo",
                link=content['logo_url'],
                left=5.67, top=0.5, width=2.0, height=0.75
            ))

        # Title - centered
        items.append(ContentItem(
            type=ContentType.HEADING1,
            name="Title",
            content=content['title'],
            font_name=theme.font_family + " Bold",
            font_size=44,
            font_color=theme.font_color,
            bold=True,
            left=1.0, top=2.0, width=11.33, height=1.2
        ))

        # Subtitle (if provided)
        if 'subtitle' in content and content['subtitle']:
            items.append(ContentItem(
                type=ContentType.PARAGRAPH,
                name="Subtitle",
                content=content['subtitle'],
                font_name=theme.font_family,
                font_size=24,
                font_color=theme.font_color,
                left=1.5, top=3.3, width=10.33, height=0.6
            ))

        # Metadata section (author, date)
        metadata_items = []
        if 'date' in content and content['date']:
            metadata_items.append(content['date'])
        if 'author' in content and content['author']:
            metadata_items.append(content['author'])

        if metadata_items:
            items.append(ContentItem(
                type=ContentType.PARAGRAPH,
                name="Metadata",
                content=" | ".join(metadata_items),
                font_name=theme.font_family,
                font_size=14,
                font_color=theme.font_color,
                italic=True,
                left=1.0, top=5.0, width=11.33, height=0.4
            ))

        return SlideLayout(
            name="Title Slide - Centered",
            type="title",
            className="title-centered",
            content=ContentItem(
                type=ContentType.COLUMN,
                content=items
            )
        )

    def _generate_left_image(self, content: Dict[str, Any], theme: Theme) -> SlideLayout:
        """Generate left-aligned title with right image (Variant 2)."""
        items: List[ContentItem] = []

        # Logo (top right)
        if 'logo_url' in content:
            items.append(ContentItem(
                type=ContentType.IMAGE,
                name="Logo",
                link=content['logo_url'],
                left=10.5, top=0.3, width=1.5, height=0.56
            ))

        # Title - left aligned
        items.append(ContentItem(
            type=ContentType.HEADING1,
            name="Title",
            content=content['title'],
            font_name=theme.font_family + " Bold",
            font_size=40,
            font_color=theme.font_color,
            bold=True,
            left=0.5, top=1.5, width=6.5, height=1.0
        ))

        # Subtitle
        if 'subtitle' in content and content['subtitle']:
            items.append(ContentItem(
                type=ContentType.PARAGRAPH,
                name="Subtitle",
                content=content['subtitle'],
                font_name=theme.font_family,
                font_size=20,
                font_color=theme.font_color,
                left=0.5, top=2.6, width=6.5, height=0.5
            ))

        # Image (right side)
        if 'image_url' in content:
            items.append(ContentItem(
                type=ContentType.IMAGE,
                name="Feature Image",
                link=content['image_url'],
                left=7.5, top=1.0, width=5.0, height=4.0
            ))

        # Metadata (bottom left)
        if 'author' in content or 'date' in content:
            meta_parts = []
            if 'date' in content:
                meta_parts.append(content['date'])
            if 'author' in content:
                meta_parts.append(content['author'])

            items.append(ContentItem(
                type=ContentType.PARAGRAPH,
                name="Metadata",
                content=" | ".join(meta_parts),
                font_name=theme.font_family,
                font_size=12,
                font_color=theme.font_color,
                left=0.5, top=5.2, width=6.5, height=0.3
            ))

        return SlideLayout(
            name="Title Slide - Left Image",
            type="title",
            className="title-left-image",
            content=ContentItem(
                type=ContentType.MULTI_COLUMN,
                columns=2,
                content=items
            )
        )

    def _generate_full_background(self, content: Dict[str, Any], theme: Theme) -> SlideLayout:
        """Generate full-screen background image with overlay text (Variant 3)."""
        items: List[ContentItem] = []

        # Background image
        if 'background_image' in content:
            items.append(ContentItem(
                type=ContentType.IMAGE,
                name="Background",
                link=content['background_image'],
                left=0, top=0, width=13.33, height=7.5
            ))

        # Title with shadow for readability
        items.append(ContentItem(
            type=ContentType.HEADING1,
            name="Title",
            content=content['title'],
            font_name=theme.font_family + " Bold",
            font_size=48,
            font_color="#FFFFFF",  # White for contrast
            bold=True,
            shadow=True,
            left=1.0, top=2.5, width=11.33, height=1.5
        ))

        # Subtitle
        if 'subtitle' in content and content['subtitle']:
            items.append(ContentItem(
                type=ContentType.PARAGRAPH,
                name="Subtitle",
                content=content['subtitle'],
                font_name=theme.font_family,
                font_size=28,
                font_color="#FFFFFF",
                shadow=True,
                left=1.0, top=4.1, width=11.33, height=0.8
            ))

        return SlideLayout(
            name="Title Slide - Full Background",
            type="title",
            className="title-full-background",
            content=ContentItem(
                type=ContentType.COLUMN,
                content=items
            )
        )

    def _generate_minimalist(self, content: Dict[str, Any], theme: Theme) -> SlideLayout:
        """Generate minimalist title slide (Variant 4)."""
        items: List[ContentItem] = []

        # Just title - large and centered
        items.append(ContentItem(
            type=ContentType.HEADING1,
            name="Title",
            content=content['title'],
            font_name=theme.font_family + " Bold",
            font_size=52,
            font_color=theme.font_color,
            bold=True,
            left=0.5, top=2.5, width=12.33, height=1.5
        ))

        # Optional subtitle - smaller
        if 'subtitle' in content and content['subtitle']:
            items.append(ContentItem(
                type=ContentType.PARAGRAPH,
                name="Subtitle",
                content=content['subtitle'],
                font_name=theme.font_family,
                font_size=20,
                font_color=theme.font_color,
                left=0.5, top=4.1, width=12.33, height=0.5
            ))

        return SlideLayout(
            name="Title Slide - Minimalist",
            type="title",
            className="title-minimalist",
            content=ContentItem(
                type=ContentType.COLUMN,
                content=items
            )
        )

    def _generate_section_divider(self, content: Dict[str, Any], theme: Theme) -> SlideLayout:
        """Generate section divider slide (Variant 5)."""
        items: List[ContentItem] = []

        # Section number (large, accent color)
        if 'section_number' in content:
            items.append(ContentItem(
                type=ContentType.HEADING1,
                name="Section Number",
                content=str(content['section_number']),
                font_name=theme.font_family + " Bold",
                font_size=120,
                font_color=theme.accent_color,
                bold=True,
                left=0.5, top=0.8, width=4.0, height=2.0
            ))

        # Section title
        items.append(ContentItem(
            type=ContentType.HEADING1,
            name="Title",
            content=content['title'],
            font_name=theme.font_family + " Bold",
            font_size=40,
            font_color=theme.font_color,
            bold=True,
            left=0.5, top=3.0, width=12.33, height=1.0
        ))

        # Optional description
        if 'description' in content and content['description']:
            items.append(ContentItem(
                type=ContentType.PARAGRAPH,
                name="Description",
                content=content['description'],
                font_name=theme.font_family,
                font_size=18,
                font_color=theme.font_color,
                left=0.5, top=4.2, width=12.33, height=0.6
            ))

        return SlideLayout(
            name="Title Slide - Section Divider",
            type="title",
            className="title-section-divider",
            content=ContentItem(
                type=ContentType.COLUMN,
                content=items
            )
        )


# Test the title slide strategy
if __name__ == "__main__":
    strategy = TitleSlideStrategy()

    # Test 1: Centered variant
    print("Test 1: Centered title slide")
    content1 = {
        'title': 'Bank 24 Collections Optimization',
        'subtitle': 'AI-Powered Solution Proposal',
        'author': 'Foundever Solutions Team',
        'date': '2026-02-05',
        'logo_url': '/path/to/logo.png'
    }
    layout1 = strategy.generate(content1)
    print(f"Layout type: {layout1.type}")
    print(f"Class name: {layout1.className}")
    print(f"Content items: {len(layout1.content.content)}")
    assert layout1.type == 'title'
    assert layout1.className == 'title-centered'
    print("✓ Passed\n")

    # Test 2: Minimalist variant
    print("Test 2: Minimalist title slide")
    content2 = {
        'title': 'Executive Summary',
        'subtitle': 'Key Findings',
        'variant': 'minimalist'
    }
    layout2 = strategy.generate(content2)
    print(f"Layout type: {layout2.type}")
    print(f"Class name: {layout2.className}")
    assert layout2.className == 'title-minimalist'
    print("✓ Passed\n")

    # Test 3: Section divider
    print("Test 3: Section divider slide")
    content3 = {
        'title': 'Implementation Strategy',
        'section_number': '03',
        'description': 'Roadmap and timeline',
        'variant': 'section_divider'
    }
    layout3 = strategy.generate(content3)
    print(f"Layout type: {layout3.type}")
    print(f"Class name: {layout3.className}")
    assert layout3.className == 'title-section-divider'
    print("✓ Passed\n")

    # Test 4: Template rendering
    print("Test 4: Template rendering")
    template = strategy.get_default_template('centered')
    rendered = strategy.generate_from_template('centered', content1)
    print(f"Rendered length: {len(rendered)} chars")
    assert 'Bank 24' in rendered
    assert 'Foundever' in rendered
    print("✓ Passed\n")

    print("All tests passed! ✓")
