"""
Intermediate Representation (IR) Models for PowerPoint Content.

Based on prizm architecture (https://github.com/mateohysa/prizm).
Provides clean separation between content, layout, and styling.
"""

from dataclasses import dataclass, field, asdict
from typing import List, Union, Optional, Dict, Any
from uuid import uuid4
from enum import Enum


class ContentType(str, Enum):
    """Content types supported by the IR system."""
    # Basic text types
    TEXT = "text"
    PARAGRAPH = "paragraph"
    HEADING1 = "heading1"
    HEADING2 = "heading2"
    HEADING3 = "heading3"
    HEADING4 = "heading4"
    TITLE = "title"

    # List types
    BULLET_LIST = "bulletList"
    NUMBERED_LIST = "numberedList"
    TODO_LIST = "todoList"

    # Layout types
    COLUMN = "column"
    RESIZABLE_COLUMN = "resizable-column"
    MULTI_COLUMN = "multiColumn"

    # Content types
    IMAGE = "image"
    TABLE = "table"
    BLOCKQUOTE = "blockquote"
    CODE_BLOCK = "codeBlock"
    CALLOUT_BOX = "calloutBox"
    DIVIDER = "divider"
    LINK = "link"

    # Special types
    BLANK = "blank"
    IMAGE_AND_TEXT = "imageAndText"
    TEXT_AND_IMAGE = "textAndImage"


class CalloutType(str, Enum):
    """Callout box types."""
    SUCCESS = "success"
    WARNING = "warning"
    INFO = "info"
    QUESTION = "question"
    CAUTION = "caution"


@dataclass
class ContentItem:
    """
    Hierarchical content representation (prizm-style IR).

    Supports nested content trees where content can be:
    - A string (simple text)
    - A list of strings (bullet points)
    - A list of ContentItems (nested structure)
    - A 2D array of strings (table data)
    """

    # Core properties
    id: str = field(default_factory=lambda: str(uuid4()))
    type: ContentType = ContentType.TEXT
    name: str = ""
    content: Union[List['ContentItem'], str, List[str], List[List[str]]] = ""

    # Layout hints
    className: Optional[str] = None
    placeholder: Optional[str] = None
    columns: Optional[int] = None
    initialRows: Optional[int] = None
    initialColumns: Optional[int] = None
    restrictToDrop: Optional[bool] = None

    # Text styling (from PPT-Translator)
    font_name: Optional[str] = None
    font_size: Optional[float] = None  # Points
    font_color: Optional[str] = None   # Hex color
    bold: Optional[bool] = None
    italic: Optional[bool] = None
    underline: Optional[bool] = None
    alignment: Optional[str] = None     # LEFT, CENTER, RIGHT, JUSTIFY

    # Positioning (from dom-to-pptx)
    left: Optional[float] = None        # Inches
    top: Optional[float] = None         # Inches
    width: Optional[float] = None       # Inches
    height: Optional[float] = None      # Inches

    # Additional properties
    alt: Optional[str] = None           # Alt text for images
    link: Optional[str] = None          # URL for links/images
    code: Optional[str] = None          # Code content
    language: Optional[str] = None      # Programming language for code blocks
    bgColor: Optional[str] = None       # Background color
    isTransparent: Optional[bool] = None
    callOutType: Optional[CalloutType] = None

    # Spacing
    line_spacing: Optional[float] = None
    space_before: Optional[float] = None
    space_after: Optional[float] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        result = asdict(self)
        # Convert enums to their values
        if isinstance(result.get('type'), ContentType):
            result['type'] = result['type'].value
        if isinstance(result.get('callOutType'), CalloutType):
            result['callOutType'] = result['callOutType'].value
        return result

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ContentItem':
        """Create from dictionary (JSON deserialization)."""
        # Convert type strings to enums
        if 'type' in data and isinstance(data['type'], str):
            data['type'] = ContentType(data['type'])
        if 'callOutType' in data and isinstance(data['callOutType'], str):
            data['callOutType'] = CalloutType(data['callOutType'])

        # Recursively convert nested ContentItems
        if 'content' in data and isinstance(data['content'], list):
            if data['content'] and isinstance(data['content'][0], dict):
                data['content'] = [cls.from_dict(item) for item in data['content']]

        return cls(**data)

    def __repr__(self) -> str:
        """String representation for debugging."""
        content_preview = str(self.content)[:50] if isinstance(self.content, str) else f"<{type(self.content).__name__}>"
        return f"ContentItem(type={self.type.value}, name='{self.name}', content={content_preview}...)"


@dataclass
class Theme:
    """
    Theme token system for consistent styling (prizm-style).

    Defines colors, fonts, and backgrounds for presentations.
    """
    name: str
    font_family: str
    font_color: str                    # Hex color
    background_color: str              # Hex color
    slide_background_color: str        # Hex color
    accent_color: str                  # Hex color
    gradient_background: Optional[str] = None
    sidebar_color: Optional[str] = None
    navbar_color: Optional[str] = None
    type: str = "light"                # 'light' or 'dark'

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Theme':
        """Create from dictionary."""
        return cls(**data)


@dataclass
class SlideLayout:
    """
    Slide layout definition (prizm-style).

    Defines the structure and arrangement of content on a slide.
    """
    name: str
    type: str
    content: ContentItem
    className: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        result = {
            'name': self.name,
            'type': self.type,
            'content': self.content.to_dict(),
            'className': self.className
        }
        return result

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'SlideLayout':
        """Create from dictionary."""
        data['content'] = ContentItem.from_dict(data['content'])
        return cls(**data)


# Predefined Foundever theme
FOUNDEVER_THEME = Theme(
    name="Foundever Default",
    font_family="Foundever Sans",
    font_color="#09092D",              # Dark blue/purple
    background_color="#FFFFFF",        # White
    slide_background_color="#FFFFFF",  # White
    accent_color="#00B4E6",            # Cyan blue
    type="light"
)

FOUNDEVER_THEME_DARK = Theme(
    name="Foundever Dark",
    font_family="Foundever Sans Bold",
    font_color="#FFFFFF",              # White
    background_color="#09092D",        # Dark blue/purple
    slide_background_color="#09092D",  # Dark blue/purple
    accent_color="#00B4E6",            # Cyan blue
    type="dark"
)


# Example layout definitions (can be expanded)
def create_title_layout(title: str = "", subtitle: str = "") -> SlideLayout:
    """Create a title slide layout."""
    return SlideLayout(
        name="Title Slide",
        type="title",
        content=ContentItem(
            type=ContentType.COLUMN,
            name="Root Column",
            content=[
                ContentItem(
                    type=ContentType.TITLE,
                    name="Title",
                    content=title,
                    placeholder="Enter title here"
                ),
                ContentItem(
                    type=ContentType.PARAGRAPH,
                    name="Subtitle",
                    content=subtitle,
                    placeholder="Enter subtitle here"
                )
            ]
        )
    )


def create_bullet_layout(title: str = "", bullets: List[str] = None) -> SlideLayout:
    """Create a bullet point slide layout."""
    bullets = bullets or ["Point 1", "Point 2", "Point 3"]

    return SlideLayout(
        name="Bullet Slide",
        type="bullet",
        content=ContentItem(
            type=ContentType.COLUMN,
            name="Root Column",
            content=[
                ContentItem(
                    type=ContentType.HEADING1,
                    name="Title",
                    content=title,
                    placeholder="Enter title here"
                ),
                ContentItem(
                    type=ContentType.BULLET_LIST,
                    name="Bullets",
                    content=bullets
                )
            ]
        )
    )


if __name__ == "__main__":
    # Example usage and testing
    print("Testing IR Models...")

    # Create a content item
    content = ContentItem(
        type=ContentType.HEADING1,
        content="Executive Summary",
        font_name="Foundever Sans Bold",
        font_size=44,
        font_color="#09092D",
        bold=True
    )
    print(f"ContentItem: {content}")

    # Serialize to dict
    content_dict = content.to_dict()
    print(f"Serialized: {content_dict}")

    # Deserialize from dict
    content_restored = ContentItem.from_dict(content_dict)
    print(f"Restored: {content_restored}")

    # Test theme
    theme = FOUNDEVER_THEME
    print(f"\nTheme: {theme.name}")
    print(f"Font: {theme.font_family}, Color: {theme.font_color}")

    # Test layout
    layout = create_bullet_layout("Key Points", ["Innovation", "Quality", "Speed"])
    print(f"\nLayout: {layout.name}")
    print(f"Content tree: {layout.content}")

    print("\nIR Models module loaded successfully!")
