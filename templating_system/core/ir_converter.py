"""
IR Converter for Format Transformations.

Handles conversions between different representations:
- IR ↔ JSON (serialization)
- IR → python-pptx (rendering)
- IR ↔ Markdown (text format)
- python-pptx → IR (extraction wrapper)
"""

import json
from typing import List, Dict, Any, Union, Optional
from pptx import Presentation
from pptx.util import Pt, Inches
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor

from .ir_models import ContentItem, ContentType, Theme, SlideLayout
from .property_extractor import PowerPointPropertyExtractor
from .layout_engine import PowerPointLayoutEngine


class IRConverter:
    """
    Convert between IR and various formats.
    
    Supports:
    - JSON serialization/deserialization
    - Rendering to python-pptx
    - Markdown conversion
    - Extraction from PowerPoint
    """
    
    @staticmethod
    def ir_to_json(content: Union[ContentItem, SlideLayout, Theme, List[ContentItem]]) -> str:
        """
        Convert IR objects to JSON string.
        
        Args:
            content: ContentItem, SlideLayout, Theme, or list of ContentItems
            
        Returns:
            JSON string
        """
        if isinstance(content, list):
            data = [item.to_dict() for item in content]
        elif hasattr(content, 'to_dict'):
            data = content.to_dict()
        else:
            raise ValueError(f"Cannot convert {type(content)} to JSON")
        
        return json.dumps(data, indent=2)
    
    @staticmethod
    def json_to_ir(json_str: str, target_type: str = 'content_item') -> Union[ContentItem, SlideLayout, Theme, List[ContentItem]]:
        """
        Convert JSON string to IR objects.
        
        Args:
            json_str: JSON string
            target_type: 'content_item', 'slide_layout', 'theme', or 'content_list'
            
        Returns:
            IR object or list of objects
        """
        data = json.loads(json_str)
        
        if target_type == 'content_item':
            return ContentItem.from_dict(data)
        elif target_type == 'slide_layout':
            return SlideLayout.from_dict(data)
        elif target_type == 'theme':
            return Theme.from_dict(data)
        elif target_type == 'content_list':
            return [ContentItem.from_dict(item) for item in data]
        else:
            raise ValueError(f"Unknown target type: {target_type}")
    
    @staticmethod
    def ir_to_markdown(items: List[ContentItem], include_positions: bool = False) -> str:
        """
        Convert IR content items to Markdown format.
        
        Args:
            items: List of ContentItem objects
            include_positions: Whether to include position comments
            
        Returns:
            Markdown string
        """
        lines = []
        
        for item in items:
            # Position comment
            if include_positions and item.left is not None:
                lines.append(f"<!-- Position: ({item.left:.2f}, {item.top:.2f}), Size: {item.width:.2f}x{item.height:.2f} -->")
            
            # Content based on type
            if item.type == ContentType.TITLE:
                lines.append(f"# {item.content}\n")
            elif item.type == ContentType.HEADING1:
                lines.append(f"## {item.content}\n")
            elif item.type == ContentType.HEADING2:
                lines.append(f"### {item.content}\n")
            elif item.type == ContentType.HEADING3:
                lines.append(f"#### {item.content}\n")
            elif item.type == ContentType.BULLET_LIST:
                if isinstance(item.content, list):
                    for bullet in item.content:
                        lines.append(f"- {bullet}")
                    lines.append("")
            elif item.type == ContentType.NUMBERED_LIST:
                if isinstance(item.content, list):
                    for i, bullet in enumerate(item.content, 1):
                        lines.append(f"{i}. {bullet}")
                    lines.append("")
            elif item.type == ContentType.CODE_BLOCK:
                lang = item.language or ""
                lines.append(f"```{lang}")
                lines.append(str(item.content))
                lines.append("```\n")
            elif item.type == ContentType.BLOCKQUOTE:
                lines.append(f"> {item.content}\n")
            elif item.type == ContentType.IMAGE:
                alt = item.alt or "Image"
                link = item.link or ""
                lines.append(f"![{alt}]({link})\n")
            elif item.type == ContentType.TABLE:
                if isinstance(item.content, list) and len(item.content) > 0:
                    # Markdown table
                    lines.append("| " + " | ".join(str(cell) for cell in item.content[0]) + " |")
                    lines.append("| " + " | ".join("---" for _ in item.content[0]) + " |")
                    for row in item.content[1:]:
                        lines.append("| " + " | ".join(str(cell) for cell in row) + " |")
                    lines.append("")
            else:
                # Default: text or paragraph
                if isinstance(item.content, str):
                    lines.append(f"{item.content}\n")
        
        return '\n'.join(lines)
    
    @staticmethod
    def markdown_to_ir(markdown: str) -> List[ContentItem]:
        """
        Convert Markdown to IR content items (basic parsing).
        
        Args:
            markdown: Markdown string
            
        Returns:
            List of ContentItem objects
        """
        items = []
        lines = markdown.split('\n')
        i = 0
        
        while i < len(lines):
            line = lines[i].strip()
            
            # Skip empty lines
            if not line:
                i += 1
                continue
            
            # Headers
            if line.startswith('# '):
                items.append(ContentItem(type=ContentType.TITLE, content=line[2:]))
            elif line.startswith('## '):
                items.append(ContentItem(type=ContentType.HEADING1, content=line[3:]))
            elif line.startswith('### '):
                items.append(ContentItem(type=ContentType.HEADING2, content=line[4:]))
            elif line.startswith('#### '):
                items.append(ContentItem(type=ContentType.HEADING3, content=line[5:]))
            
            # Bullet list
            elif line.startswith('- '):
                bullets = []
                while i < len(lines) and lines[i].strip().startswith('- '):
                    bullets.append(lines[i].strip()[2:])
                    i += 1
                items.append(ContentItem(type=ContentType.BULLET_LIST, content=bullets))
                continue
            
            # Numbered list
            elif line and line[0].isdigit() and '. ' in line:
                bullets = []
                while i < len(lines) and lines[i].strip() and lines[i].strip()[0].isdigit():
                    parts = lines[i].strip().split('. ', 1)
                    if len(parts) == 2:
                        bullets.append(parts[1])
                    i += 1
                items.append(ContentItem(type=ContentType.NUMBERED_LIST, content=bullets))
                continue
            
            # Code block
            elif line.startswith('```'):
                lang = line[3:].strip()
                code_lines = []
                i += 1
                while i < len(lines) and not lines[i].strip().startswith('```'):
                    code_lines.append(lines[i])
                    i += 1
                items.append(ContentItem(
                    type=ContentType.CODE_BLOCK,
                    content='\n'.join(code_lines),
                    language=lang if lang else None
                ))
            
            # Blockquote
            elif line.startswith('> '):
                items.append(ContentItem(type=ContentType.BLOCKQUOTE, content=line[2:]))
            
            # Image
            elif line.startswith('!['):
                # Parse ![alt](url)
                if '](' in line and line.endswith(')'):
                    alt = line[2:line.index('](')]
                    url = line[line.index('](') + 2:-1]
                    items.append(ContentItem(
                        type=ContentType.IMAGE,
                        alt=alt,
                        link=url
                    ))
            
            # Regular paragraph
            else:
                items.append(ContentItem(type=ContentType.PARAGRAPH, content=line))
            
            i += 1
        
        return items
    
    @staticmethod
    def render_item_to_slide(
        slide,
        item: ContentItem,
        theme: Optional[Theme] = None
    ):
        """
        Render a single ContentItem to a PowerPoint slide.
        
        Args:
            slide: python-pptx Slide object
            item: ContentItem to render
            theme: Optional theme for styling
        """
        layout_engine = PowerPointLayoutEngine(slide)
        
        # Determine positioning
        left = item.left if item.left is not None else 1.0
        top = item.top if item.top is not None else 1.0
        width = item.width if item.width is not None else 8.0
        height = item.height if item.height is not None else 1.0
        
        # Get content text
        if isinstance(item.content, str):
            text = item.content
        elif isinstance(item.content, list) and all(isinstance(x, str) for x in item.content):
            text = '\n'.join(f"• {line}" for line in item.content)
        else:
            text = str(item.content)
        
        # Add textbox with properties
        properties = {
            'text': text,
            'font_name': item.font_name or (theme.font_family if theme else 'Arial'),
            'font_size': item.font_size or 18,
            'font_color': item.font_color or (theme.font_color if theme else '#000000'),
            'bold': item.bold or False,
            'italic': item.italic or False
        }
        
        shape = layout_engine.add_positioned_shape(
            'textbox',
            left, top, width, height,
            properties
        )
        
        # Apply background color if specified
        if item.bgColor:
            try:
                color_hex = item.bgColor.lstrip('#')
                r, g, b = int(color_hex[0:2], 16), int(color_hex[2:4], 16), int(color_hex[4:6], 16)
                shape.fill.solid()
                shape.fill.fore_color.rgb = RGBColor(r, g, b)
            except:
                pass
        
        return shape
    
    @staticmethod
    def render_ir_to_presentation(
        items: List[ContentItem],
        output_path: str,
        theme: Optional[Theme] = None,
        title: str = "Generated Presentation"
    ):
        """
        Render IR content items to a PowerPoint presentation.
        
        Args:
            items: List of ContentItem objects
            output_path: Path to save presentation
            theme: Optional theme for styling
            title: Presentation title
        """
        prs = Presentation()
        
        # Apply theme to presentation if provided
        if theme:
            # Set default font
            # Note: python-pptx doesn't have direct theme support, 
            # so we apply it per-slide
            pass
        
        # Create title slide
        title_layout = prs.slide_layouts[0]
        slide = prs.slides.add_slide(title_layout)
        slide.shapes.title.text = title
        
        # Create content slide
        blank_layout = prs.slide_layouts[6]  # Blank layout
        slide = prs.slides.add_slide(blank_layout)
        
        # Render all items
        for item in items:
            try:
                IRConverter.render_item_to_slide(slide, item, theme)
            except Exception as e:
                print(f"Warning: Failed to render item {item.name}: {e}")
                continue
        
        # Save presentation
        prs.save(output_path)
    
    @staticmethod
    def extract_from_presentation(
        presentation_path: str,
        slide_index: int = 0
    ) -> List[ContentItem]:
        """
        Extract IR from a PowerPoint presentation (wrapper).
        
        Args:
            presentation_path: Path to PowerPoint file
            slide_index: Slide to extract from
            
        Returns:
            List of ContentItem objects
        """
        extractor = PowerPointPropertyExtractor(presentation_path)
        return extractor.extract_slide_to_ir(slide_index)


if __name__ == "__main__":
    # Test IR converter
    print("Testing IR Converter...")
    
    # Test JSON serialization
    item = ContentItem(
        type=ContentType.HEADING1,
        content="Test Heading",
        font_name="Arial",
        font_size=32,
        bold=True,
        left=1.0,
        top=1.0,
        width=8.0,
        height=1.0
    )
    
    json_str = IRConverter.ir_to_json(item)
    print("✓ Converted IR to JSON")
    print(f"  JSON length: {len(json_str)} chars")
    
    restored = IRConverter.json_to_ir(json_str, 'content_item')
    print(f"✓ Restored IR from JSON: {restored.type.value}, '{restored.content}'")
    
    # Test Markdown conversion
    items = [
        ContentItem(type=ContentType.TITLE, content="My Presentation"),
        ContentItem(type=ContentType.HEADING1, content="Introduction"),
        ContentItem(type=ContentType.BULLET_LIST, content=["Point 1", "Point 2", "Point 3"]),
        ContentItem(type=ContentType.PARAGRAPH, content="This is a paragraph."),
    ]
    
    markdown = IRConverter.ir_to_markdown(items)
    print("✓ Converted IR to Markdown:")
    print("---")
    print(markdown)
    print("---")
    
    parsed = IRConverter.markdown_to_ir(markdown)
    print(f"✓ Parsed Markdown back to IR: {len(parsed)} items")
    for p in parsed:
        print(f"  - {p.type.value}: {str(p.content)[:50]}")
    
    # Test PowerPoint rendering
    output_path = "/tmp/test_render.pptx"
    IRConverter.render_ir_to_presentation(
        items,
        output_path,
        title="Test Presentation"
    )
    print(f"✓ Rendered IR to PowerPoint: {output_path}")
    
    # Test extraction
    extracted = IRConverter.extract_from_presentation(output_path, slide_index=1)
    print(f"✓ Extracted {len(extracted)} items from presentation")
    
    print("\nIR Converter module loaded successfully!")
