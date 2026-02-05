"""
Property Extractor for PowerPoint Slides.

Based on PPT-Translator concepts (https://github.com/ibrahem-mohamedabodeif/PPT-Translator).
Extracts text, shape, and styling properties from existing PowerPoint presentations
for format-preserving operations.
"""

from typing import List, Dict, Any, Optional, Tuple
from pptx import Presentation
from pptx.util import Pt, Inches
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE_TYPE

from .ir_models import ContentItem, ContentType, Theme


class PowerPointPropertyExtractor:
    """
    Extract properties from PowerPoint slides for format preservation.
    
    Provides:
    - Text property extraction (font, size, color, formatting)
    - Shape property extraction (position, size, type)
    - Style extraction (fills, borders, shadows)
    - Conversion to IR format
    """
    
    def __init__(self, presentation_path: Optional[str] = None):
        """
        Initialize property extractor.
        
        Args:
            presentation_path: Optional path to existing PowerPoint file
        """
        self.presentation = None
        if presentation_path:
            self.load_presentation(presentation_path)
    
    def load_presentation(self, path: str):
        """Load a PowerPoint presentation."""
        self.presentation = Presentation(path)
    
    def extract_text_properties(self, paragraph) -> Dict[str, Any]:
        """
        Extract text formatting properties from a paragraph.
        
        Args:
            paragraph: python-pptx Paragraph object
            
        Returns:
            Dictionary of text properties
        """
        properties = {}
        
        if paragraph.runs:
            run = paragraph.runs[0]  # Get first run for properties
            font = run.font
            
            # Font properties
            if font.name:
                properties['font_name'] = font.name
            if font.size:
                properties['font_size'] = font.size.pt
            if font.color.type:
                try:
                    rgb = font.color.rgb
                    properties['font_color'] = f"#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}"
                except:
                    pass
            
            # Text styling
            properties['bold'] = font.bold if font.bold is not None else False
            properties['italic'] = font.italic if font.italic is not None else False
            properties['underline'] = font.underline if font.underline is not None else False
        
        # Alignment
        if paragraph.alignment:
            alignment_map = {
                PP_ALIGN.LEFT: 'LEFT',
                PP_ALIGN.CENTER: 'CENTER',
                PP_ALIGN.RIGHT: 'RIGHT',
                PP_ALIGN.JUSTIFY: 'JUSTIFY'
            }
            properties['alignment'] = alignment_map.get(paragraph.alignment, 'LEFT')
        
        # Spacing
        if paragraph.line_spacing:
            properties['line_spacing'] = paragraph.line_spacing
        if paragraph.space_before:
            properties['space_before'] = paragraph.space_before.pt
        if paragraph.space_after:
            properties['space_after'] = paragraph.space_after.pt
        
        return properties
    
    def extract_shape_properties(self, shape) -> Dict[str, Any]:
        """
        Extract positioning and sizing properties from a shape.
        
        Args:
            shape: python-pptx Shape object
            
        Returns:
            Dictionary of shape properties
        """
        properties = {
            'left': shape.left.inches if hasattr(shape.left, 'inches') else 0,
            'top': shape.top.inches if hasattr(shape.top, 'inches') else 0,
            'width': shape.width.inches if hasattr(shape.width, 'inches') else 0,
            'height': shape.height.inches if hasattr(shape.height, 'inches') else 0,
        }
        
        # Shape name and type
        if hasattr(shape, 'name'):
            properties['name'] = shape.name
        if hasattr(shape, 'shape_type'):
            properties['shape_type'] = str(shape.shape_type)
        
        return properties
    
    def extract_fill_properties(self, shape) -> Dict[str, Any]:
        """
        Extract fill properties from a shape.
        
        Args:
            shape: python-pptx Shape object
            
        Returns:
            Dictionary of fill properties
        """
        properties = {}
        
        if not hasattr(shape, 'fill'):
            return properties
        
        fill = shape.fill
        
        # Background type
        if fill.type:
            properties['fill_type'] = str(fill.type)
        
        # Solid fill
        try:
            if fill.type == 1:  # MSO_FILL.SOLID
                rgb = fill.fore_color.rgb
                properties['bgColor'] = f"#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}"
        except:
            pass
        
        return properties
    
    def extract_text_from_shape(self, shape) -> str:
        """
        Extract all text content from a shape.
        
        Args:
            shape: python-pptx Shape object
            
        Returns:
            Concatenated text content
        """
        if not hasattr(shape, 'text_frame'):
            return ""
        
        text_parts = []
        for paragraph in shape.text_frame.paragraphs:
            text_parts.append(paragraph.text)
        
        return '\n'.join(text_parts)
    
    def extract_shape_to_ir(self, shape) -> ContentItem:
        """
        Convert a PowerPoint shape to IR ContentItem.
        
        Args:
            shape: python-pptx Shape object
            
        Returns:
            ContentItem representation
        """
        # Get base properties
        shape_props = self.extract_shape_properties(shape)
        fill_props = self.extract_fill_properties(shape)
        
        # Determine content type
        content_type = ContentType.TEXT
        if shape.shape_type == MSO_SHAPE_TYPE.PICTURE:
            content_type = ContentType.IMAGE
        elif shape.shape_type == MSO_SHAPE_TYPE.TABLE:
            content_type = ContentType.TABLE
        elif shape.shape_type == MSO_SHAPE_TYPE.PLACEHOLDER:
            content_type = ContentType.TEXT
        
        # Extract text and properties
        content = self.extract_text_from_shape(shape)
        text_props = {}
        
        if hasattr(shape, 'text_frame') and shape.text_frame.paragraphs:
            text_props = self.extract_text_properties(shape.text_frame.paragraphs[0])
        
        # Build ContentItem
        return ContentItem(
            type=content_type,
            name=shape_props.get('name', ''),
            content=content,
            left=shape_props.get('left'),
            top=shape_props.get('top'),
            width=shape_props.get('width'),
            height=shape_props.get('height'),
            font_name=text_props.get('font_name'),
            font_size=text_props.get('font_size'),
            font_color=text_props.get('font_color'),
            bold=text_props.get('bold'),
            italic=text_props.get('italic'),
            underline=text_props.get('underline'),
            alignment=text_props.get('alignment'),
            bgColor=fill_props.get('bgColor'),
            line_spacing=text_props.get('line_spacing'),
            space_before=text_props.get('space_before'),
            space_after=text_props.get('space_after')
        )
    
    def extract_slide_to_ir(self, slide_index: int = 0) -> List[ContentItem]:
        """
        Extract all shapes from a slide to IR format.
        
        Args:
            slide_index: Index of slide to extract (0-based)
            
        Returns:
            List of ContentItem objects
        """
        if not self.presentation:
            raise ValueError("No presentation loaded")
        
        if slide_index >= len(self.presentation.slides):
            raise ValueError(f"Slide index {slide_index} out of range")
        
        slide = self.presentation.slides[slide_index]
        items = []
        
        for shape in slide.shapes:
            try:
                item = self.extract_shape_to_ir(shape)
                items.append(item)
            except Exception as e:
                print(f"Warning: Failed to extract shape {shape.name}: {e}")
                continue
        
        return items
    
    def extract_theme_colors(self, slide_index: int = 0) -> Dict[str, str]:
        """
        Extract theme colors from a slide.
        
        Args:
            slide_index: Index of slide to extract from
            
        Returns:
            Dictionary of color names to hex values
        """
        if not self.presentation:
            raise ValueError("No presentation loaded")
        
        colors = {}
        slide = self.presentation.slides[slide_index]
        
        # Try to extract from slide background
        try:
            if hasattr(slide.background, 'fill'):
                fill = slide.background.fill
                if fill.type == 1:  # Solid fill
                    rgb = fill.fore_color.rgb
                    colors['background'] = f"#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}"
        except:
            pass
        
        # Extract accent colors from shapes
        for shape in slide.shapes:
            try:
                if hasattr(shape, 'fill') and shape.fill.type == 1:
                    rgb = shape.fill.fore_color.rgb
                    color_hex = f"#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}"
                    if 'accent' not in colors:
                        colors['accent'] = color_hex
            except:
                pass
        
        return colors
    
    @staticmethod
    def create_theme_from_slide(
        presentation_path: str,
        slide_index: int = 0,
        theme_name: str = "Extracted Theme"
    ) -> Theme:
        """
        Create a Theme object from an existing slide.
        
        Args:
            presentation_path: Path to PowerPoint file
            slide_index: Slide to extract theme from
            theme_name: Name for the theme
            
        Returns:
            Theme object
        """
        extractor = PowerPointPropertyExtractor(presentation_path)
        colors = extractor.extract_theme_colors(slide_index)
        
        # Extract font from first text shape
        font_family = "Arial"
        font_color = "#000000"
        
        slide = extractor.presentation.slides[slide_index]
        for shape in slide.shapes:
            if hasattr(shape, 'text_frame') and shape.text_frame.paragraphs:
                props = extractor.extract_text_properties(shape.text_frame.paragraphs[0])
                if 'font_name' in props:
                    font_family = props['font_name']
                if 'font_color' in props:
                    font_color = props['font_color']
                break
        
        return Theme(
            name=theme_name,
            font_family=font_family,
            font_color=font_color,
            background_color=colors.get('background', '#FFFFFF'),
            slide_background_color=colors.get('background', '#FFFFFF'),
            accent_color=colors.get('accent', '#0066CC'),
            type='light' if colors.get('background', '#FFFFFF').upper() in ['#FFFFFF', '#FFF'] else 'dark'
        )


if __name__ == "__main__":
    # Test property extractor
    print("Testing Property Extractor...")
    
    # Test without loading a file (unit tests)
    extractor = PowerPointPropertyExtractor()
    print("✓ PropertyExtractor initialized")
    
    # Test mock data extraction
    from pptx import Presentation
    from pptx.util import Inches, Pt
    
    # Create test presentation
    prs = Presentation()
    slide = prs.slides.add_slide(prs.slide_layouts[1])  # Title and Content layout
    
    # Add title
    title = slide.shapes.title
    title.text = "Test Slide"
    title.text_frame.paragraphs[0].font.name = "Arial"
    title.text_frame.paragraphs[0].font.size = Pt(44)
    title.text_frame.paragraphs[0].font.bold = True
    
    # Add content textbox
    left = Inches(1)
    top = Inches(2)
    width = Inches(8)
    height = Inches(3)
    textbox = slide.shapes.add_textbox(left, top, width, height)
    text_frame = textbox.text_frame
    text_frame.text = "Test content"
    p = text_frame.paragraphs[0]
    p.font.size = Pt(18)
    p.font.name = "Arial"
    
    # Save test file
    test_path = "/tmp/test_extraction.pptx"
    prs.save(test_path)
    print(f"✓ Created test presentation: {test_path}")
    
    # Load and extract
    extractor.load_presentation(test_path)
    print("✓ Loaded test presentation")
    
    # Extract to IR
    items = extractor.extract_slide_to_ir(0)
    print(f"✓ Extracted {len(items)} shapes to IR format:")
    for item in items:
        print(f"  - {item.type.value}: '{item.content[:50]}...' at ({item.left:.2f}, {item.top:.2f})")
        if item.font_name:
            print(f"    Font: {item.font_name} {item.font_size}pt, Bold: {item.bold}")
    
    # Extract theme
    theme = extractor.create_theme_from_slide(test_path, 0, "Test Theme")
    print(f"✓ Extracted theme: {theme.name}")
    print(f"  Font: {theme.font_family}")
    print(f"  Colors: fg={theme.font_color}, bg={theme.background_color}, accent={theme.accent_color}")
    
    print("\nProperty Extractor module loaded successfully!")
