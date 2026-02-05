"""
Slide Generation Strategies

Strategy pattern implementations for different slide types.
"""

from .base_strategy import SlideGenerationStrategy
from .title_slide_strategy import TitleSlideStrategy
from .bullet_slide_strategy import BulletSlideStrategy
from .image_text_slide_strategy import ImageTextSlideStrategy
from .table_slide_strategy import TableSlideStrategy

__all__ = [
    'SlideGenerationStrategy',
    'TitleSlideStrategy',
    'BulletSlideStrategy',
    'ImageTextSlideStrategy',
    'TableSlideStrategy'
]
