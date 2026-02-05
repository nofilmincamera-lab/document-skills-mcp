"""
Layout Engine for PowerPoint Shape Positioning.

Based on dom-to-pptx concepts (https://github.com/atharva9167j/dom-to-pptx).
Provides box model calculations, scale/offset positioning, and coordinate transformations.
"""

import math
from typing import List, Tuple, Optional, Dict, Any
from pptx.util import Inches, Pt
from pptx.enum.shapes import MSO_SHAPE

from .ir_models import ContentItem, Theme


class PowerPointLayoutEngine:
    """
    Layout engine for positioning PowerPoint shapes using dom-to-pptx concepts.

    Provides:
    - Box model calculations (scale, offset)
    - Coordinate transformations (px → inches)
    - Content fitting algorithms
    - Shadow conversion (Cartesian → Polar)
    """

    # Constants
    SLIDE_WIDTH_IN = 10.0
    SLIDE_HEIGHT_IN = 5.625  # 16:9 aspect ratio
    PX_TO_INCH = 1.0 / 96.0

    def __init__(self, slide):
        """
        Initialize layout engine for a slide.

        Args:
            slide: python-pptx Slide object
        """
        self.slide = slide
        self.root_x = 0.0
        self.root_y = 0.0

    def calculate_scale(self, content_width: float, content_height: float) -> float:
        """
        Calculate scale factor to fit content in slide.

        Args:
            content_width: Content width in inches
            content_height: Content height in inches

        Returns:
            Scale factor (< 1.0 if content needs to be shrunk, >= 1.0 if it can be enlarged)
        """
        scale_x = self.SLIDE_WIDTH_IN / content_width if content_width > 0 else 1.0
        scale_y = self.SLIDE_HEIGHT_IN / content_height if content_height > 0 else 1.0

        return min(scale_x, scale_y)

    def calculate_offsets(self, content_width: float, content_height: float, scale: float) -> Tuple[float, float]:
        """
        Calculate centering offsets for content.

        Args:
            content_width: Content width in inches
            content_height: Content height in inches
            scale: Scale factor

        Returns:
            Tuple of (offset_x, offset_y) in inches
        """
        scaled_width = content_width * scale
        scaled_height = content_height * scale

        off_x = (self.SLIDE_WIDTH_IN - scaled_width) / 2.0
        off_y = (self.SLIDE_HEIGHT_IN - scaled_height) / 2.0

        return off_x, off_y

    def transform_coordinates(
        self,
        x: float,
        y: float,
        root_x: float,
        root_y: float,
        scale: float,
        off_x: float,
        off_y: float
    ) -> Tuple[Inches, Inches]:
        """
        Transform coordinates from content space to slide space.

        Args:
            x: X coordinate in content space (inches)
            y: Y coordinate in content space (inches)
            root_x: Root X offset (inches)
            root_y: Root Y offset (inches)
            scale: Scale factor
            off_x: Centering offset X (inches)
            off_y: Centering offset Y (inches)

        Returns:
            Tuple of (Inches(x), Inches(y)) for PowerPoint
        """
        x_in = (x - root_x) * scale + off_x
        y_in = (y - root_y) * scale + off_y

        return Inches(x_in), Inches(y_in)

    def fit_content(
        self,
        content_items: List[ContentItem],
        target_area: Optional[Tuple[float, float, float, float]] = None
    ) -> List[ContentItem]:
        """
        Scale and position content items to fit in target area.

        Args:
            content_items: List of ContentItem objects with positioning
            target_area: Optional (left, top, width, height) in inches.
                        Defaults to full slide.

        Returns:
            List of ContentItem objects with transformed positions
        """
        if not target_area:
            target_area = (0, 0, self.SLIDE_WIDTH_IN, self.SLIDE_HEIGHT_IN)

        # Filter items that have positioning
        positioned_items = [
            item for item in content_items
            if item.left is not None and item.top is not None
            and item.width is not None and item.height is not None
        ]

        if not positioned_items:
            return content_items

        # Calculate bounding box
        min_x = min(item.left for item in positioned_items)
        min_y = min(item.top for item in positioned_items)
        max_x = max(item.left + item.width for item in positioned_items)
        max_y = max(item.top + item.height for item in positioned_items)

        content_w = max_x - min_x
        content_h = max_y - min_y

        # Calculate scale
        scale = min(
            target_area[2] / content_w if content_w > 0 else 1.0,
            target_area[3] / content_h if content_h > 0 else 1.0
        )

        # Calculate offsets
        off_x = target_area[0] + (target_area[2] - content_w * scale) / 2
        off_y = target_area[1] + (target_area[3] - content_h * scale) / 2

        # Transform all items
        result = []
        for item in content_items:
            if item.left is not None:
                # Create new item with transformed position
                transformed = ContentItem(
                    id=item.id,
                    type=item.type,
                    name=item.name,
                    content=item.content,
                    left=(item.left - min_x) * scale + off_x,
                    top=(item.top - min_y) * scale + off_y,
                    width=item.width * scale,
                    height=item.height * scale,
                    # Copy all other properties
                    font_name=item.font_name,
                    font_size=item.font_size,
                    font_color=item.font_color,
                    bold=item.bold,
                    italic=item.italic,
                    alignment=item.alignment
                )
                result.append(transformed)
            else:
                result.append(item)

        return result

    @staticmethod
    def convert_shadow_to_polar(x_px: float, y_px: float, blur_px: float) -> Dict[str, float]:
        """
        Convert CSS-style shadow (Cartesian) to PowerPoint shadow (Polar).

        PowerPoint shadows use:
        - Angle: 0-360 degrees
        - Distance: Points
        - Blur: Points

        Args:
            x_px: X offset in pixels
            y_px: Y offset in pixels
            blur_px: Blur radius in pixels

        Returns:
            Dictionary with 'angle', 'distance', 'blur' in PowerPoint units
        """
        # Convert pixels to points (1px = 0.75pt)
        distance_pt = math.sqrt(x_px**2 + y_px**2) * 0.75
        blur_pt = blur_px * 0.75

        # Calculate angle
        angle_rad = math.atan2(y_px, x_px)
        angle_deg = math.degrees(angle_rad)

        # Normalize angle to 0-360
        if angle_deg < 0:
            angle_deg += 360

        return {
            "angle": angle_deg,
            "distance": distance_pt,
            "blur": blur_pt
        }

    @staticmethod
    def calculate_border_radius(
        width: float,
        height: float,
        radii: Tuple[float, float, float, float]
    ) -> Tuple[float, float, float, float]:
        """
        Calculate clamped border radii to prevent overlap (CSS spec).

        Args:
            width: Shape width in inches
            height: Shape height in inches
            radii: Tuple of (top-left, top-right, bottom-right, bottom-left) radii

        Returns:
            Tuple of clamped radii
        """
        tl, tr, br, bl = radii

        # Calculate clamping factor
        factors = []
        if tl + tr > 0:
            factors.append(width / (tl + tr))
        if tr + br > 0:
            factors.append(height / (tr + br))
        if br + bl > 0:
            factors.append(width / (br + bl))
        if bl + tl > 0:
            factors.append(height / (bl + tl))

        factor = min(factors) if factors else 1.0

        # Clamp if necessary
        if factor < 1:
            tl *= factor
            tr *= factor
            br *= factor
            bl *= factor

        return (tl, tr, br, bl)

    def add_positioned_shape(
        self,
        shape_type: str,
        left: float,
        top: float,
        width: float,
        height: float,
        properties: Optional[Dict[str, Any]] = None
    ):
        """
        Add a shape with absolute positioning.

        Args:
            shape_type: 'textbox' or 'rectangle'
            left: X position in inches
            top: Y position in inches
            width: Width in inches
            height: Height in inches
            properties: Optional dict of text/style properties

        Returns:
            Created shape object
        """
        properties = properties or {}

        if shape_type == "textbox":
            shape = self.slide.shapes.add_textbox(
                Inches(left), Inches(top),
                Inches(width), Inches(height)
            )

            # Apply text properties
            if "text" in properties:
                text_frame = shape.text_frame
                text_frame.text = properties["text"]

                # Apply formatting
                if text_frame.paragraphs:
                    paragraph = text_frame.paragraphs[0]

                    if "font_name" in properties:
                        paragraph.font.name = properties["font_name"]
                    if "font_size" in properties:
                        paragraph.font.size = Pt(properties["font_size"])
                    if "font_color" in properties:
                        from pptx.dml.color import RGBColor
                        color_hex = properties["font_color"].lstrip('#')
                        r = int(color_hex[0:2], 16)
                        g = int(color_hex[2:4], 16)
                        b = int(color_hex[4:6], 16)
                        paragraph.font.color.rgb = RGBColor(r, g, b)
                    if "bold" in properties:
                        paragraph.font.bold = properties["bold"]
                    if "italic" in properties:
                        paragraph.font.italic = properties["italic"]

        elif shape_type == "rectangle":
            shape = self.slide.shapes.add_shape(
                MSO_SHAPE.RECTANGLE,
                Inches(left), Inches(top),
                Inches(width), Inches(height)
            )

        return shape


if __name__ == "__main__":
    # Test layout engine
    print("Testing Layout Engine...")

    # Test scale calculation
    engine = PowerPointLayoutEngine(None)

    scale = engine.calculate_scale(content_width=8.0, content_height=4.0)
    print(f"Scale for 8x4 content: {scale:.2f}")

    # Test offset calculation
    offsets = engine.calculate_offsets(8.0, 4.0, scale)
    print(f"Offsets: x={offsets[0]:.2f}, y={offsets[1]:.2f}")

    # Test shadow conversion
    shadow = engine.convert_shadow_to_polar(x_px=4, y_px=8, blur_px=12)
    print(f"Shadow: angle={shadow['angle']:.1f}°, distance={shadow['distance']:.1f}pt, blur={shadow['blur']:.1f}pt")

    # Test border radius clamping
    radii = engine.calculate_border_radius(
        width=2.0,
        height=1.0,
        radii=(0.5, 0.5, 0.5, 0.5)
    )
    print(f"Clamped radii: {radii}")

    # Test content fitting
    from .ir_models import ContentItem, ContentType

    items = [
        ContentItem(type=ContentType.TEXT, left=0, top=0, width=2, height=1, content="Item 1"),
        ContentItem(type=ContentType.TEXT, left=2.5, top=0, width=2, height=1, content="Item 2"),
        ContentItem(type=ContentType.TEXT, left=0, top=1.5, width=2, height=1, content="Item 3"),
    ]

    fitted = engine.fit_content(items, target_area=(0.5, 1.0, 9.0, 4.0))
    print(f"\nFitted {len(fitted)} items:")
    for item in fitted:
        print(f"  {item.content}: left={item.left:.2f}, top={item.top:.2f}, w={item.width:.2f}, h={item.height:.2f}")

    print("\nLayout Engine module loaded successfully!")
