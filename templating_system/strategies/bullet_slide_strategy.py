"""
Bullet Slide Strategy

Generates bullet point slides with hierarchical lists, smart formatting,
and automatic content organization. Most common slide type in business presentations.
"""

from typing import Dict, Any, Optional, List, Union
from .base_strategy import SlideGenerationStrategy
from ..core import (
    SlideLayout, ContentItem, ContentType, Theme,
    FOUNDEVER_THEME
)


class BulletSlideStrategy(SlideGenerationStrategy):
    """Generate bullet point slides with smart formatting."""

    VARIANTS = ['single', 'two_column', 'icon', 'numbered', 'mixed']
    MAX_BULLETS_SINGLE = 7
    MAX_BULLETS_TWO_COLUMN = 12

    def __init__(self):
        super().__init__()

    def generate(self, content: Dict[str, Any], theme: Optional[Theme] = None) -> SlideLayout:
        """
        Generate bullet slide from content.

        Args:
            content: Dictionary with keys:
                - title: Slide title
                - bullets: List of bullet items (strings or dicts with 'text' and 'sub_bullets')
                - variant: Layout variant (default: auto-selected)
                - numbered: Boolean for numbered list (default: False)

            theme: Optional theme override

        Returns:
            SlideLayout for bullet slide
        """
        theme = self._get_theme(theme)
        bullets = content.get('bullets', [])

        # Auto-select variant if not specified
        variant = content.get('variant')
        if not variant:
            variant = self._select_variant(bullets, content)

        if variant == 'two_column':
            return self._generate_two_column(content, theme)
        elif variant == 'numbered':
            return self._generate_numbered(content, theme)
        elif variant == 'icon':
            return self._generate_icon(content, theme)
        else:
            return self._generate_single_column(content, theme)

    def get_default_template(self, variant: str) -> str:
        """Get template string for variant."""
        templates = {
            'single': """{{title}}

{{#each bullets}}
• {{text}}
{{/each}}""",

            'numbered': """{{title}}

{{#each bullets}}
{{index}}. {{text}}
{{/each}}""",

            'icon': """{{title}}

{{#each bullets}}
{{icon}} {{text}}
{{/each}}"""
        }
        return templates.get(variant, templates['single'])

    def _select_variant(self, bullets: List, content: Dict[str, Any]) -> str:
        """Auto-select best variant based on content."""
        num_bullets = len(bullets)

        if content.get('numbered', False):
            return 'numbered'
        elif num_bullets > self.MAX_BULLETS_SINGLE:
            return 'two_column'
        elif all(isinstance(b, dict) and 'icon' in b for b in bullets):
            return 'icon'
        else:
            return 'single'

    def _generate_single_column(self, content: Dict[str, Any], theme: Theme) -> SlideLayout:
        """Generate single column bullet slide (Variant 1)."""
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

        # Bullets - use pre-flattened structure for template engine compatibility
        bullets = content.get('bullets', [])
        bullet_items = self._flatten_bullets(bullets)

        # Create bullet list content
        bullet_text_lines = []
        for item in bullet_items:
            bullet_text_lines.append(item['text'])

        items.append(ContentItem(
            type=ContentType.BULLET_LIST,
            name="Bullets",
            content=bullet_text_lines,
            font_name=theme.font_family,
            font_size=18,
            left=0.75, top=1.5, width=11.83, height=5.0
        ))

        return SlideLayout(
            name="Bullet Slide - Single Column",
            type="bullet",
            className="bullet-single-column",
            content=ContentItem(
                type=ContentType.COLUMN,
                content=items
            )
        )

    def _generate_two_column(self, content: Dict[str, Any], theme: Theme) -> SlideLayout:
        """Generate two column bullet slide (Variant 2)."""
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

        bullets = content.get('bullets', [])
        bullet_items = self._flatten_bullets(bullets)

        # Split bullets into two columns
        mid_point = len(bullet_items) // 2
        left_bullets = [item['text'] for item in bullet_items[:mid_point]]
        right_bullets = [item['text'] for item in bullet_items[mid_point:]]

        # Left column
        items.append(ContentItem(
            type=ContentType.BULLET_LIST,
            name="Bullets Left",
            content=left_bullets,
            font_name=theme.font_family,
            font_size=16,
            left=0.5, top=1.5, width=6.0, height=5.0
        ))

        # Right column
        items.append(ContentItem(
            type=ContentType.BULLET_LIST,
            name="Bullets Right",
            content=right_bullets,
            font_name=theme.font_family,
            font_size=16,
            left=6.75, top=1.5, width=6.0, height=5.0
        ))

        return SlideLayout(
            name="Bullet Slide - Two Column",
            type="bullet",
            className="bullet-two-column",
            content=ContentItem(
                type=ContentType.MULTI_COLUMN,
                columns=2,
                content=items
            )
        )

    def _generate_numbered(self, content: Dict[str, Any], theme: Theme) -> SlideLayout:
        """Generate numbered list slide (Variant 4)."""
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

        bullets = content.get('bullets', [])
        bullet_items = self._flatten_bullets(bullets)

        # Create numbered list
        numbered_lines = []
        for i, item in enumerate(bullet_items, 1):
            numbered_lines.append(f"{i}. {item['text']}")

        items.append(ContentItem(
            type=ContentType.PARAGRAPH,
            name="Numbered List",
            content="\n".join(numbered_lines),
            font_name=theme.font_family,
            font_size=18,
            left=0.75, top=1.5, width=11.83, height=5.0
        ))

        return SlideLayout(
            name="Bullet Slide - Numbered",
            type="bullet",
            className="bullet-numbered",
            content=ContentItem(
                type=ContentType.COLUMN,
                content=items
            )
        )

    def _generate_icon(self, content: Dict[str, Any], theme: Theme) -> SlideLayout:
        """Generate icon bullet slide (Variant 3)."""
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

        bullets = content.get('bullets', [])

        # Create icon bullets
        icon_lines = []
        for bullet in bullets:
            if isinstance(bullet, dict):
                icon = bullet.get('icon', '•')
                text = bullet.get('text', '')
                icon_lines.append(f"{icon} {text}")
            else:
                icon_lines.append(f"• {bullet}")

        items.append(ContentItem(
            type=ContentType.PARAGRAPH,
            name="Icon Bullets",
            content="\n".join(icon_lines),
            font_name=theme.font_family,
            font_size=20,
            left=0.75, top=1.5, width=11.83, height=5.0
        ))

        return SlideLayout(
            name="Bullet Slide - Icon",
            type="bullet",
            className="bullet-icon",
            content=ContentItem(
                type=ContentType.COLUMN,
                content=items
            )
        )

    def _flatten_bullets(self, bullets: List[Union[str, Dict]]) -> List[Dict[str, str]]:
        """
        Flatten hierarchical bullet structure into a flat list with indentation.

        This is a workaround for the template engine's limitation with deeply
        nested loops (loop within conditional within loop).

        Args:
            bullets: List of bullet items (strings or dicts with 'text' and 'sub_bullets')

        Returns:
            Flat list of dicts with 'indent' and 'text' keys
        """
        flattened = []

        for bullet in bullets:
            if isinstance(bullet, str):
                flattened.append({'indent': '• ', 'text': bullet})
            elif isinstance(bullet, dict):
                # Main bullet
                text = bullet.get('text', '')
                flattened.append({'indent': '• ', 'text': text})

                # Sub-bullets
                sub_bullets = bullet.get('sub_bullets', [])
                for sub in sub_bullets:
                    if isinstance(sub, str):
                        flattened.append({'indent': '  - ', 'text': sub})
                    elif isinstance(sub, dict):
                        sub_text = sub.get('text', '')
                        flattened.append({'indent': '  - ', 'text': sub_text})

        return flattened


# Test the bullet slide strategy
if __name__ == "__main__":
    strategy = BulletSlideStrategy()

    # Test 1: Single column with simple bullets
    print("Test 1: Single column bullet slide")
    content1 = {
        'title': 'Key Benefits',
        'bullets': [
            'Reduce operational costs by 40%',
            'Improve processing efficiency 68x',
            'Enhance customer satisfaction',
            'Real-time analytics and reporting'
        ]
    }
    layout1 = strategy.generate(content1)
    print(f"Layout type: {layout1.type}")
    print(f"Class name: {layout1.className}")
    assert layout1.className == 'bullet-single-column'
    print("✓ Passed\n")

    # Test 2: Two column (auto-selected due to count)
    print("Test 2: Two column bullet slide (auto-selected)")
    content2 = {
        'title': 'Comprehensive Solution Features',
        'bullets': [
            'Feature 1',
            'Feature 2',
            'Feature 3',
            'Feature 4',
            'Feature 5',
            'Feature 6',
            'Feature 7',
            'Feature 8',
            'Feature 9',
            'Feature 10'
        ]
    }
    layout2 = strategy.generate(content2)
    print(f"Class name: {layout2.className}")
    assert layout2.className == 'bullet-two-column'
    print("✓ Passed\n")

    # Test 3: Numbered list
    print("Test 3: Numbered list slide")
    content3 = {
        'title': 'Implementation Steps',
        'bullets': [
            'Initial assessment and planning',
            'System integration and setup',
            'Team training and onboarding',
            'Pilot program launch',
            'Full deployment'
        ],
        'numbered': True
    }
    layout3 = strategy.generate(content3)
    print(f"Class name: {layout3.className}")
    assert layout3.className == 'bullet-numbered'
    print("✓ Passed\n")

    # Test 4: Icon bullets
    print("Test 4: Icon bullet slide")
    content4 = {
        'title': 'Strategic Priorities',
        'bullets': [
            {'icon': '🎯', 'text': 'Goal-oriented approach'},
            {'icon': '💡', 'text': 'Innovation-driven solutions'},
            {'icon': '📊', 'text': 'Data-driven decisions'},
            {'icon': '🚀', 'text': 'Rapid deployment'}
        ]
    }
    layout4 = strategy.generate(content4)
    print(f"Class name: {layout4.className}")
    assert layout4.className == 'bullet-icon'
    print("✓ Passed\n")

    # Test 5: Hierarchical bullets (flattened structure)
    print("Test 5: Hierarchical bullets with sub-bullets")
    content5 = {
        'title': 'Detailed Benefits',
        'bullets': [
            {
                'text': 'Cost Reduction',
                'sub_bullets': ['40% operational savings', 'ROI in 12 months']
            },
            {
                'text': 'Efficiency Gains',
                'sub_bullets': ['68x faster processing', 'Automated workflows']
            }
        ]
    }
    layout5 = strategy.generate(content5)
    print(f"Class name: {layout5.className}")
    assert layout5.type == 'bullet'
    # Verify flattening worked
    flattened = strategy._flatten_bullets(content5['bullets'])
    print(f"Flattened items: {len(flattened)} (expected 6)")
    assert len(flattened) == 6
    print("✓ Passed\n")

    # Test 6: Template rendering
    print("Test 6: Template rendering")
    template = strategy.get_default_template('single')
    # Convert content for template (needs 'text' keys)
    template_content = {
        'title': content1['title'],
        'bullets': [{'text': b} for b in content1['bullets']]
    }
    rendered = strategy.generate_from_template('single', template_content)
    print(f"Rendered length: {len(rendered)} chars")
    print(f"Rendered preview: {rendered[:100]}...")
    assert 'Key Benefits' in rendered
    assert 'operational costs' in rendered
    print("✓ Passed\n")

    print("All tests passed! ✓")
