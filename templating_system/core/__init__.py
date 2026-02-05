"""
Core modules for PowerPoint templating system.

This package contains:
- ir_models: Intermediate Representation data structures (prizm concepts)
- layout_engine: Layout calculations and positioning (dom-to-pptx concepts)
- property_extractor: Format extraction from existing slides (PPT-Translator concepts)
- ir_converter: Conversions between different formats
"""

from .ir_models import (
    ContentItem,
    ContentType,
    Theme,
    SlideLayout,
    CalloutType,
    FOUNDEVER_THEME,
    FOUNDEVER_THEME_DARK,
    create_title_layout,
    create_bullet_layout
)

from .layout_engine import PowerPointLayoutEngine
from .property_extractor import PowerPointPropertyExtractor
from .ir_converter import IRConverter
from .template_engine import TemplateEngine

__all__ = [
    'ContentItem',
    'ContentType',
    'Theme',
    'SlideLayout',
    'CalloutType',
    'FOUNDEVER_THEME',
    'FOUNDEVER_THEME_DARK',
    'create_title_layout',
    'create_bullet_layout',
    'PowerPointLayoutEngine',
    'PowerPointPropertyExtractor',
    'IRConverter',
    'TemplateEngine'
]
