"""
Base Strategy Pattern for Slide Generation

Provides abstract base class that all slide generation strategies inherit from.
Integrates with Template Engine for variable substitution.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List
from ..core import (
    SlideLayout, ContentItem, ContentType, Theme,
    FOUNDEVER_THEME, TemplateEngine
)


class SlideGenerationStrategy(ABC):
    """Abstract base class for slide generation strategies."""

    def __init__(self):
        self.template_engine = TemplateEngine()
        self.template_library: Dict[str, str] = {}

    @abstractmethod
    def generate(self, content: Dict[str, Any], theme: Optional[Theme] = None) -> SlideLayout:
        """
        Generate a slide layout from content data.

        Args:
            content: Dictionary containing slide content and configuration
            theme: Optional theme override (defaults to FOUNDEVER_THEME)

        Returns:
            SlideLayout object ready to be rendered to PowerPoint
        """
        pass

    @abstractmethod
    def get_default_template(self, variant: str) -> str:
        """
        Return template string for a given variant.

        Args:
            variant: Name of the layout variant

        Returns:
            Template string with variable tags
        """
        pass

    def generate_from_template(
        self,
        template_name: str,
        context: Dict[str, Any],
        theme: Optional[Theme] = None
    ) -> str:
        """
        Generate slide content from a named template.

        Args:
            template_name: Name of template to use (or variant)
            context: Variable context for template rendering
            theme: Optional theme override

        Returns:
            Rendered template string
        """
        # Get template
        template = self.template_library.get(template_name)
        if not template:
            template = self.get_default_template(template_name)

        # Render template
        rendered = self.template_engine.render(template, context)

        return rendered

    def _get_theme(self, theme: Optional[Theme] = None) -> Theme:
        """Get theme, defaulting to FOUNDEVER_THEME."""
        return theme or FOUNDEVER_THEME

    def _parse_template_to_layout(
        self,
        rendered_content: str,
        slide_type: str,
        theme: Theme
    ) -> SlideLayout:
        """
        Parse rendered template content into SlideLayout.

        This is a helper that strategies can use to convert rendered
        template strings into proper IR structures.

        Args:
            rendered_content: The rendered template string
            slide_type: Type of slide (title, bullet, etc.)
            theme: Theme to apply

        Returns:
            SlideLayout object
        """
        # This is a simplified parser - strategies will often build
        # layouts directly rather than parsing rendered text
        lines = rendered_content.strip().split('\n')

        # Basic parsing logic - strategies should override as needed
        content_items: List[ContentItem] = []

        for line in lines:
            line = line.strip()
            if line:
                # Simple text content item
                content_items.append(
                    ContentItem(
                        type=ContentType.TEXT,
                        content=line
                    )
                )

        return SlideLayout(
            name=f"{slide_type} Slide",
            type=slide_type,
            content=ContentItem(
                type=ContentType.COLUMN,
                content=content_items
            )
        )
