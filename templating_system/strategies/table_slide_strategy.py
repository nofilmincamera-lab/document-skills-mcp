"""
Table Slide Strategy

Generates data tables with professional formatting, highlighting, and comparison layouts.
Essential for presenting structured data, metrics, and comparisons.
"""

from typing import Dict, Any, Optional, List, Union
from .base_strategy import SlideGenerationStrategy
from ..core import (
    SlideLayout, ContentItem, ContentType, Theme,
    FOUNDEVER_THEME
)


class TableSlideStrategy(SlideGenerationStrategy):
    """Generate table slides with structured data."""

    VARIANTS = ['simple', 'comparison', 'highlighted', 'competitive']
    MAX_ROWS_VISIBLE = 12
    MAX_COLS_VISIBLE = 6

    def __init__(self):
        super().__init__()

    def generate(self, content: Dict[str, Any], theme: Optional[Theme] = None) -> SlideLayout:
        """
        Generate table slide from content.

        Args:
            content: Dictionary with keys:
                - title: Slide title
                - table_data: Dictionary with 'headers' and 'rows'
                - variant: Layout variant (default: 'simple')
                - highlight_column: Column index to highlight (optional)
                - highlight_row: Row index to highlight (optional)

            theme: Optional theme override

        Returns:
            SlideLayout for table slide
        """
        theme = self._get_theme(theme)
        variant = content.get('variant', 'simple')

        table_data = content.get('table_data', {})

        # Validate dimensions
        if 'rows' in table_data and len(table_data['rows']) > self.MAX_ROWS_VISIBLE:
            print(f"Warning: Table has {len(table_data['rows'])} rows, "
                  f"max recommended is {self.MAX_ROWS_VISIBLE}")

        if variant == 'comparison':
            return self._generate_comparison(content, theme)
        elif variant == 'highlighted':
            return self._generate_highlighted(content, theme)
        elif variant == 'competitive':
            return self._generate_competitive(content, theme)
        else:
            return self._generate_simple(content, theme)

    def get_default_template(self, variant: str) -> str:
        """Get template string for variant."""
        templates = {
            'simple': """{{title}}

{{#with table_data}}
Headers: {{#each headers}}{{this}}{{/each}}
{{#each rows}}
Row: {{#each this}}{{this}}{{/each}}
{{/each}}
{{/with}}""",

            'comparison': """{{title}}

Metric | Before | After | Change"""
        }
        return templates.get(variant, templates['simple'])

    def _generate_simple(self, content: Dict[str, Any], theme: Theme) -> SlideLayout:
        """Generate simple data table (Variant 1)."""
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

        # Table
        table_data = content.get('table_data', {})
        if table_data:
            headers = table_data.get('headers', [])
            rows = table_data.get('rows', [])

            # Build table content (headers + rows)
            table_rows = []
            if headers:
                table_rows.append(headers)
            table_rows.extend(rows)

            items.append(ContentItem(
                type=ContentType.TABLE,
                name="Data Table",
                content=table_rows,
                left=1.0, top=1.5, width=11.33, height=5.0
            ))

        return SlideLayout(
            name="Table Slide - Simple",
            type="table",
            className="table-simple",
            content=ContentItem(
                type=ContentType.COLUMN,
                content=items
            )
        )

    def _generate_comparison(self, content: Dict[str, Any], theme: Theme) -> SlideLayout:
        """Generate before/after comparison table (Variant 2)."""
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

        # Comparison table with special formatting
        table_data = content.get('table_data', {})
        if table_data:
            headers = table_data.get('headers', ['Metric', 'Before', 'After', 'Change'])
            rows = table_data.get('rows', [])

            table_rows = [headers] + rows

            items.append(ContentItem(
                type=ContentType.TABLE,
                name="Comparison Table",
                content=table_rows,
                left=1.0, top=1.5, width=11.33, height=5.0
            ))

        return SlideLayout(
            name="Table Slide - Comparison",
            type="table",
            className="table-comparison",
            content=ContentItem(
                type=ContentType.COLUMN,
                content=items
            )
        )

    def _generate_highlighted(self, content: Dict[str, Any], theme: Theme) -> SlideLayout:
        """Generate table with highlighted cells (Variant 3)."""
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

        # Table with highlighting
        table_data = content.get('table_data', {})
        if table_data:
            headers = table_data.get('headers', [])
            rows = table_data.get('rows', [])

            # Build table (highlighting would be handled by renderer)
            table_rows = [headers] + rows

            items.append(ContentItem(
                type=ContentType.TABLE,
                name="Highlighted Table",
                content=table_rows,
                left=1.0, top=1.5, width=11.33, height=5.0
            ))

            # Add note about highlights if specified
            if 'highlight_note' in content:
                items.append(ContentItem(
                    type=ContentType.PARAGRAPH,
                    name="Note",
                    content=content['highlight_note'],
                    font_name=theme.font_family,
                    font_size=12,
                    italic=True,
                    left=1.0, top=6.6, width=11.33, height=0.3
                ))

        return SlideLayout(
            name="Table Slide - Highlighted",
            type="table",
            className="table-highlighted",
            content=ContentItem(
                type=ContentType.COLUMN,
                content=items
            )
        )

    def _generate_competitive(self, content: Dict[str, Any], theme: Theme) -> SlideLayout:
        """Generate competitive matrix table (Variant 4)."""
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

        # Competitive matrix
        table_data = content.get('table_data', {})
        if table_data:
            headers = table_data.get('headers', ['Feature', 'Us', 'Competitor A', 'Competitor B'])
            rows = table_data.get('rows', [])

            table_rows = [headers] + rows

            items.append(ContentItem(
                type=ContentType.TABLE,
                name="Competitive Matrix",
                content=table_rows,
                left=1.0, top=1.5, width=11.33, height=5.0
            ))

        return SlideLayout(
            name="Table Slide - Competitive",
            type="table",
            className="table-competitive",
            content=ContentItem(
                type=ContentType.COLUMN,
                content=items
            )
        )


# Test the table slide strategy
if __name__ == "__main__":
    strategy = TableSlideStrategy()

    # Test 1: Simple table
    print("Test 1: Simple data table")
    content1 = {
        'title': 'Quarterly Results',
        'table_data': {
            'headers': ['Quarter', 'Revenue', 'Profit', 'Growth'],
            'rows': [
                ['Q1 2026', '$100K', '$20K', '10%'],
                ['Q2 2026', '$120K', '$25K', '20%'],
                ['Q3 2026', '$140K', '$30K', '17%'],
                ['Q4 2026', '$160K', '$35K', '14%']
            ]
        }
    }
    layout1 = strategy.generate(content1)
    print(f"Layout type: {layout1.type}")
    print(f"Class name: {layout1.className}")
    assert layout1.className == 'table-simple'
    print("✓ Passed\n")

    # Test 2: Comparison table
    print("Test 2: Before/After comparison table")
    content2 = {
        'title': 'Performance Improvements',
        'table_data': {
            'headers': ['Metric', 'Before', 'After', 'Change'],
            'rows': [
                ['Processing Speed', '1x', '68x', '↑ 6700%'],
                ['Cost per Transaction', '$100', '$60', '↓ 40%'],
                ['Customer Satisfaction', '85%', '95%', '↑ 10%']
            ]
        },
        'variant': 'comparison'
    }
    layout2 = strategy.generate(content2)
    print(f"Class name: {layout2.className}")
    assert layout2.className == 'table-comparison'
    print("✓ Passed\n")

    # Test 3: Highlighted table
    print("Test 3: Table with highlights")
    content3 = {
        'title': 'Regional Performance',
        'table_data': {
            'headers': ['Region', 'Q1', 'Q2', 'Q3'],
            'rows': [
                ['North', '45%', '52%', '58%'],
                ['South', '38%', '41%', '43%'],
                ['East', '22%', '28%', '35%']
            ]
        },
        'variant': 'highlighted',
        'highlight_note': 'Best and worst performers highlighted'
    }
    layout3 = strategy.generate(content3)
    print(f"Class name: {layout3.className}")
    assert layout3.className == 'table-highlighted'
    print("✓ Passed\n")

    # Test 4: Competitive matrix
    print("Test 4: Competitive matrix")
    content4 = {
        'title': 'Feature Comparison',
        'table_data': {
            'headers': ['Feature', 'Us', 'Comp A', 'Comp B'],
            'rows': [
                ['Price', '✓', '✗', '✓'],
                ['Quality', '✓✓', '✓', '✓'],
                ['Speed', '✓✓', '✓', '✗'],
                ['Support', '✓✓', '✓', '✓']
            ]
        },
        'variant': 'competitive'
    }
    layout4 = strategy.generate(content4)
    print(f"Class name: {layout4.className}")
    assert layout4.className == 'table-competitive'
    print("✓ Passed\n")

    # Test 5: Template rendering
    print("Test 5: Template rendering")
    template = strategy.get_default_template('simple')
    rendered = strategy.generate_from_template('simple', content1)
    print(f"Rendered length: {len(rendered)} chars")
    assert 'Quarterly Results' in rendered
    print("✓ Passed\n")

    # Test 6: Large table warning
    print("Test 6: Large table validation")
    content_large = {
        'title': 'Large Dataset',
        'table_data': {
            'headers': ['Col1', 'Col2', 'Col3'],
            'rows': [['Data'] * 3 for _ in range(15)]
        }
    }
    layout_large = strategy.generate(content_large)
    print("Warning displayed for large table")
    print("✓ Passed\n")

    print("All tests passed! ✓")
