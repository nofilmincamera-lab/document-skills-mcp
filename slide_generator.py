#!/usr/bin/env python3
"""
Slide Generator - End-to-End Slide Generation from Library

Combines all phases to generate PowerPoint slides from library templates.
Supports iterative testing and refinement.
"""

import json
import io
import sys
from pathlib import Path
from typing import Dict, List, Optional, Any
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE_TYPE
from pptx.dml.color import RGBColor

# Add PPT-Translator to path
sys.path.insert(0, str(Path(__file__).parent / "archive" / "converters" / "ppt_translator"))

from ppt_translator.pipeline import (
    get_shape_properties,
    apply_shape_properties,
    get_table_properties,
    apply_table_properties
)

from slide_library_indexer import SlideLibraryIndexer
from variable_detector import VariableDetector
from content_mapper import ContentMapper
from slide_package_extractor import SlidePackageExtractor
from diagram_helpers import DiagramHelpers

# Optional: Semantic search integration
try:
    from slide_semantic_search import FoundeverSlideSemanticSearch
    SEMANTIC_SEARCH_AVAILABLE = True
except ImportError:
    SEMANTIC_SEARCH_AVAILABLE = False


class SlideGenerator:
    """
    End-to-end slide generator using library templates.
    Combines indexing, variable detection, content mapping, and slide creation.
    """

    def __init__(
        self,
        library_path: Path,
        api_key: Optional[str] = None,
        use_semantic_search: bool = False
    ):
        """
        Initialize the generator.

        Args:
            library_path: Path to slide library
            api_key: Optional Perplexity API key
            use_semantic_search: Enable semantic search (requires Qdrant + Ollama)
        """
        self.library_path = Path(library_path)
        self.indexer = SlideLibraryIndexer(library_path)
        self.detector = VariableDetector()
        self.mapper = ContentMapper(api_key=api_key) if api_key else None

        # Optional semantic search
        self.semantic_search = None
        if use_semantic_search and SEMANTIC_SEARCH_AVAILABLE:
            try:
                self.semantic_search = FoundeverSlideSemanticSearch()
                print("Semantic search enabled")
            except Exception as e:
                print(f"Warning: Could not enable semantic search: {e}")

        # Load or build index
        index_path = self.library_path / "slide_library_index.json"
        if index_path.exists():
            print(f"Loading existing index from {index_path}")
            with open(index_path, 'r') as f:
                self.indexer.index_data = json.load(f)
        else:
            print("Building new index...")
            self.indexer.build_index(output_path=index_path)

    def generate_slide(
        self,
        topic: str,
        user_content: Dict[str, Any],
        output_path: Path,
        variant_preference: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Generate a PowerPoint slide from library template.

        Args:
            topic: Topic to search for (e.g., "compliance", "qa automation")
            user_content: User content to fill in variables
            output_path: Path to save generated .pptx
            variant_preference: Optional preference (e.g., "image_heavy", "bullets")

        Returns:
            Generation result with metadata
        """
        print(f"\n{'='*70}")
        print(f"GENERATING SLIDE: {topic}")
        print(f"{'='*70}\n")

        # Phase 1: Find matching slides
        print("Phase 1: Searching library...")
        search_results = self.indexer.search(topic)

        if not search_results:
            return {
                "success": False,
                "error": f"No slides found for topic: {topic}"
            }

        print(f"  Found {len(search_results)} matching slides")

        # Filter by preference if specified
        if variant_preference:
            filtered = [s for s in search_results if s["layout_type"] == variant_preference]
            if filtered:
                search_results = filtered
                print(f"  Filtered to {len(search_results)} {variant_preference} variants")

        # Select best variant
        if self.mapper and len(search_results) > 1:
            print("\nPhase 1b: AI variant selection...")
            user_reqs = f"Topic: {topic}, Content: {json.dumps(user_content, indent=2)}"
            selection = self.mapper.select_variant(search_results[:5], user_reqs)
            source_slide = selection["variant"]
            print(f"  Selected: {source_slide['filename']}")
            print(f"  Reasoning: {selection['reasoning']}")
        else:
            source_slide = search_results[0]
            print(f"  Using first match: {source_slide['filename']}")

        # Phase 2: Analyze variables
        print("\nPhase 2: Analyzing variables...")
        source_path = Path(source_slide["absolute_path"])

        analysis = self.detector.analyze_slide(source_path, slide_idx=0)

        variable_types = list(set([
            c["classification"]["variable_type"]
            for c in analysis["components"]
            if c["classification"]["type"] == "variable"
            and c["classification"]["variable_type"]
        ]))

        print(f"  Found {len(variable_types)} variable types: {', '.join(variable_types)}")

        # Phase 3: Map content
        print("\nPhase 3: Mapping content to variables...")
        if self.mapper:
            mappings = self.mapper.map_content_simple(user_content, variable_types)
            print(f"  Mapped {len(mappings)} variables:")
            for var_type, value in mappings.items():
                print(f"    {var_type} → {value}")
        else:
            # Direct mapping without AI
            mappings = {vt: user_content.get(vt, f"[{vt}]") for vt in variable_types}
            print(f"  Direct mapped {len(mappings)} variables (no AI)")

        # Phase 4: Generate slide
        print("\nPhase 4: Generating PowerPoint slide...")
        result = self._create_slide_from_template(
            source_path,
            analysis,
            mappings,
            output_path
        )

        print(f"\n✓ Slide generated: {output_path}")

        return {
            "success": True,
            "source_slide": source_slide["filename"],
            "source_path": str(source_path),
            "output_path": str(output_path),
            "mappings": mappings,
            "variable_types": variable_types,
            "analysis": analysis
        }

    def _create_slide_from_template(
        self,
        source_path: Path,
        analysis: Dict,
        mappings: Dict[str, str],
        output_path: Path
    ) -> bool:
        """
        Create PowerPoint slide by copying template and replacing variables.

        Args:
            source_path: Path to source .pptx
            analysis: Variable analysis
            mappings: Variable mappings
            output_path: Output path

        Returns:
            Success boolean
        """
        # Load source presentation
        source_prs = Presentation(str(source_path))
        source_slide = source_prs.slides[0]

        # Create new presentation
        prs = Presentation()
        prs.slide_width = source_prs.slide_width
        prs.slide_height = source_prs.slide_height

        # Add blank slide
        blank_slide_layout = prs.slide_layouts[6]  # Blank layout
        slide = prs.slides.add_slide(blank_slide_layout)

        # Copy shapes from source
        for shape in source_slide.shapes:
            self._copy_shape(shape, slide, analysis, mappings)

        # Save
        output_path.parent.mkdir(parents=True, exist_ok=True)
        prs.save(str(output_path))

        return True

    def _copy_shape(self, source_shape, target_slide, analysis, mappings, skip_groups=False):
        """Copy a shape from source to target, replacing variables."""
        try:
            # Get shape type
            shape_type = source_shape.shape_type

            # Handle groups - only copy members, not the group container
            if shape_type == MSO_SHAPE_TYPE.GROUP:
                # Only process group members if we're not already inside a group
                if not skip_groups:
                    self._copy_group(source_shape, target_slide, analysis, mappings)
                return

            # Handle LINE shapes (connectors, straight lines, etc.)
            if shape_type == 9:  # MSO_SHAPE_TYPE.LINE
                self._copy_line(source_shape, target_slide)
                return

            # Handle pictures/images
            if shape_type == MSO_SHAPE_TYPE.PICTURE:
                self._copy_picture(source_shape, target_slide)

            # Handle tables
            elif shape_type == MSO_SHAPE_TYPE.TABLE:
                self._copy_table(source_shape, target_slide, analysis, mappings)

            # Handle placeholders
            elif source_shape.is_placeholder:
                self._copy_placeholder(source_shape, target_slide, analysis, mappings)

            # Handle text boxes and shapes with text
            elif hasattr(source_shape, "text_frame"):
                self._copy_textbox(source_shape, target_slide, analysis, mappings)

            # Handle other shapes (rectangles, etc.)
            else:
                self._copy_generic_shape(source_shape, target_slide)

        except Exception as e:
            print(f"Warning: Could not copy shape {getattr(source_shape, 'name', 'unknown')}: {e}")

    def _copy_picture(self, source_shape, target_slide):
        """Copy a picture/image shape."""
        try:
            # Get image bytes
            image_stream = io.BytesIO(source_shape.image.blob)

            # Add picture with same position and size
            target_slide.shapes.add_picture(
                image_stream,
                source_shape.left,
                source_shape.top,
                source_shape.width,
                source_shape.height
            )
        except Exception as e:
            print(f"Warning: Could not copy picture: {e}")

    def _copy_table(self, source_shape, target_slide, analysis, mappings):
        """Copy a table shape with variable replacement using PPT-Translator property extraction."""
        try:
            table = source_shape.table

            # Extract ALL table properties using PPT-Translator
            table_properties = get_table_properties(table)

            # Replace text content in cells based on variable mappings
            for row in table_properties["cells"]:
                for cell in row:
                    if cell["text"]:
                        cell["text"] = self._replace_text(cell["text"], analysis, mappings)

            # Add table with same dimensions
            graphic_frame = target_slide.shapes.add_table(
                table_properties["rows"],
                table_properties["cols"],
                source_shape.left,
                source_shape.top,
                source_shape.width,
                source_shape.height
            )

            target_table = graphic_frame.table

            # Apply ALL table properties (fonts, colors, alignment, margins, etc.)
            apply_table_properties(target_table, table_properties)

        except Exception as e:
            print(f"Warning: Could not copy table: {e}")

    def _copy_group(self, source_group, target_slide, analysis, mappings):
        """Copy a group shape by copying each member (flatten the group)."""
        try:
            # Copy each member of the group individually
            # This flattens the group structure but preserves all shapes
            for shape in source_group.shapes:
                # Pass skip_groups=True to avoid infinite recursion with nested groups
                self._copy_shape(shape, target_slide, analysis, mappings, skip_groups=False)
        except Exception as e:
            print(f"Warning: Could not copy group: {e}")

    def _copy_placeholder(self, source_shape, target_slide, analysis, mappings):
        """Copy a placeholder shape."""
        try:
            # For now, treat placeholders like text boxes
            if hasattr(source_shape, "text_frame"):
                self._copy_textbox(source_shape, target_slide, analysis, mappings)
        except Exception as e:
            print(f"Warning: Could not copy placeholder: {e}")

    def _copy_textbox(self, source_shape, target_slide, analysis, mappings):
        """Copy a text box with variable replacement using PPT-Translator property extraction."""
        try:
            # Extract ALL properties from source shape using PPT-Translator
            shape_properties = get_shape_properties(source_shape)

            # Replace text content based on variable mappings
            original_text = shape_properties["text"]
            replaced_text = self._replace_text(original_text, analysis, mappings)
            shape_properties["text"] = replaced_text

            # Create new text box
            txBox = target_slide.shapes.add_textbox(
                source_shape.left,
                source_shape.top,
                source_shape.width,
                source_shape.height
            )

            # Apply ALL properties (fonts, colors, alignment, spacing, etc.)
            apply_shape_properties(txBox, shape_properties)

            # NEW: Apply shape fill and border properties
            self._copy_shape_fill(source_shape, txBox)
            self._copy_shape_line(source_shape, txBox)
            self._copy_shape_effects(source_shape, txBox)

        except Exception as e:
            print(f"Warning: Could not copy textbox: {e}")

    def _copy_generic_shape(self, source_shape, target_slide):
        """Copy other shape types (rectangles, etc.)."""
        try:
            # Add auto shape with same position and size
            target_shape = target_slide.shapes.add_shape(
                source_shape.auto_shape_type,
                source_shape.left,
                source_shape.top,
                source_shape.width,
                source_shape.height
            )

            # Apply fill, line, and effects
            self._copy_shape_fill(source_shape, target_shape)
            self._copy_shape_line(source_shape, target_shape)
            self._copy_shape_effects(source_shape, target_shape)

        except Exception as e:
            # If can't determine shape type, skip it
            print(f"Warning: Could not copy generic shape: {e}")

    def _copy_line(self, source_shape, target_slide):
        """Copy LINE shapes (connectors, straight lines, arrows)."""
        try:
            from pptx.enum.shapes import MSO_CONNECTOR

            # Add connector as a straight line with same position and dimensions
            line = target_slide.shapes.add_connector(
                MSO_CONNECTOR.STRAIGHT,
                source_shape.left,
                source_shape.top,
                source_shape.left + source_shape.width,
                source_shape.top + source_shape.height
            )

            # Apply line properties (color, width, dash style)
            self._copy_shape_line(source_shape, line)

        except Exception as e:
            print(f"Warning: Could not copy line shape: {e}")

    def _copy_shape_fill(self, source_shape, target_shape):
        """Copy shape fill properties (colors, gradients, patterns)."""
        try:
            if not hasattr(source_shape, 'fill') or not hasattr(target_shape, 'fill'):
                return

            source_fill = source_shape.fill
            target_fill = target_shape.fill

            # Get fill type
            fill_type = source_fill.type

            # Solid fill
            if fill_type == 1:  # MSO_FILL_TYPE.SOLID
                target_fill.solid()
                if source_fill.fore_color.type == 1:  # RGB color
                    target_fill.fore_color.rgb = source_fill.fore_color.rgb

            # Gradient fill
            elif fill_type == 3:  # MSO_FILL_TYPE.GRADIENT
                # python-pptx has limited gradient support
                # Fall back to solid fill with first gradient color
                target_fill.solid()
                try:
                    if hasattr(source_fill, 'gradient_stops') and len(source_fill.gradient_stops) > 0:
                        first_stop = source_fill.gradient_stops[0]
                        if first_stop.color.type == 1:
                            target_fill.fore_color.rgb = first_stop.color.rgb
                except:
                    pass

            # Pattern fill
            elif fill_type == 4:  # MSO_FILL_TYPE.PATTERNED
                # Pattern fills have limited support, use foreground color
                target_fill.solid()
                if hasattr(source_fill, 'fore_color') and source_fill.fore_color.type == 1:
                    target_fill.fore_color.rgb = source_fill.fore_color.rgb

            # Background/no fill
            elif fill_type == 0:  # MSO_FILL_TYPE.BACKGROUND
                target_fill.background()

        except Exception as e:
            # Silently skip fill errors to avoid breaking slide generation
            pass

    def _copy_shape_line(self, source_shape, target_shape):
        """Copy shape line/border properties (color, width, dash style)."""
        try:
            if not hasattr(source_shape, 'line') or not hasattr(target_shape, 'line'):
                return

            source_line = source_shape.line
            target_line = target_shape.line

            # Copy line color
            if hasattr(source_line, 'color') and source_line.color.type == 1:  # RGB color
                target_line.color.rgb = source_line.color.rgb

            # Copy line width
            if hasattr(source_line, 'width') and source_line.width:
                target_line.width = source_line.width

            # Copy dash style
            if hasattr(source_line, 'dash_style') and source_line.dash_style:
                try:
                    target_line.dash_style = source_line.dash_style
                except:
                    pass  # Some dash styles may not be supported

        except Exception as e:
            # Silently skip line errors to avoid breaking slide generation
            pass

    def _copy_shape_effects(self, source_shape, target_shape):
        """Copy shape effects (shadows, reflections, 3D)."""
        try:
            if not hasattr(source_shape, 'shadow') or not hasattr(target_shape, 'shadow'):
                return

            source_shadow = source_shape.shadow
            target_shadow = target_shape.shadow

            # Copy shadow if present
            if source_shadow.inherit:
                target_shadow.inherit = True
            else:
                # Copy basic shadow properties
                if hasattr(source_shadow, 'visible'):
                    target_shadow.visible = source_shadow.visible

                # Note: python-pptx has limited shadow property support
                # More advanced shadow, reflection, and 3D effects are not fully supported

        except Exception as e:
            # Silently skip effects errors to avoid breaking slide generation
            pass

    def _replace_text(self, text: str, analysis: Dict, mappings: Dict[str, str]) -> str:
        """Replace text based on variable mappings."""
        replaced_text = text

        for component in analysis["components"]:
            if component["text"] == text:
                classification = component["classification"]
                if classification["type"] == "variable" and classification["variable_type"]:
                    var_type = classification["variable_type"]
                    if var_type in mappings:
                        replaced_text = mappings[var_type]
                        break

        return replaced_text

    def _copy_text_formatting(self, source_tf, target_tf):
        """Copy text formatting from source to target text frame."""
        try:
            if source_tf.paragraphs and target_tf.paragraphs:
                for src_para, tgt_para in zip(source_tf.paragraphs, target_tf.paragraphs):
                    if src_para.runs and tgt_para.runs:
                        for src_run, tgt_run in zip(src_para.runs, tgt_para.runs):
                            if src_run.font.size:
                                tgt_run.font.size = src_run.font.size
                            if src_run.font.name:
                                tgt_run.font.name = src_run.font.name
                            if src_run.font.bold is not None:
                                tgt_run.font.bold = src_run.font.bold
        except Exception as e:
            print(f"Warning: Could not copy text formatting: {e}")

    def add_diagram_to_slide(
        self,
        slide,
        diagram_type: str,
        diagram_data: Dict[str, Any]
    ):
        """
        Add a diagram to an existing slide using diagram helpers.

        Args:
            slide: python-pptx slide object
            diagram_type: Type of diagram (icon_grid, process_flow, timeline, comparison)
            diagram_data: Data for the diagram

        Returns:
            True if successful, False otherwise
        """
        try:
            helper = DiagramHelpers(slide)

            if diagram_type == "icon_grid":
                helper.create_icon_grid(
                    items=diagram_data.get("items", []),
                    layout=diagram_data.get("layout", "3x3"),
                    start_x=diagram_data.get("start_x", 1.0),
                    start_y=diagram_data.get("start_y", 2.0)
                )
            elif diagram_type == "process_flow":
                helper.create_process_flow(
                    steps=diagram_data.get("steps", []),
                    direction=diagram_data.get("direction", "horizontal"),
                    start_x=diagram_data.get("start_x", 1.5),
                    start_y=diagram_data.get("start_y", 2.5)
                )
            elif diagram_type == "timeline":
                helper.create_timeline(
                    milestones=diagram_data.get("milestones", []),
                    start_x=diagram_data.get("start_x", 1.0),
                    start_y=diagram_data.get("start_y", 3.5)
                )
            elif diagram_type == "comparison":
                helper.create_comparison_matrix(
                    options=diagram_data.get("options", []),
                    start_x=diagram_data.get("start_x", 1.0),
                    start_y=diagram_data.get("start_y", 2.0)
                )
            else:
                print(f"Unknown diagram type: {diagram_type}")
                return False

            return True
        except Exception as e:
            print(f"Error adding diagram: {e}")
            return False

    def compare_slides(self, source_path: Path, generated_path: Path) -> Dict[str, Any]:
        """
        Compare source and generated slides.

        Args:
            source_path: Source .pptx path
            generated_path: Generated .pptx path

        Returns:
            Comparison results
        """
        source_prs = Presentation(str(source_path))
        gen_prs = Presentation(str(generated_path))

        source_slide = source_prs.slides[0]
        gen_slide = gen_prs.slides[0]

        comparison = {
            "shape_count_match": len(source_slide.shapes) == len(gen_slide.shapes),
            "source_shapes": len(source_slide.shapes),
            "generated_shapes": len(gen_slide.shapes),
            "text_components": []
        }

        # Compare text content
        for src_shape, gen_shape in zip(source_slide.shapes, gen_slide.shapes):
            if hasattr(src_shape, "text_frame") and hasattr(gen_shape, "text_frame"):
                comparison["text_components"].append({
                    "source_text": src_shape.text,
                    "generated_text": gen_shape.text,
                    "match": src_shape.text == gen_shape.text,
                    "was_replaced": src_shape.text != gen_shape.text
                })

        return comparison


def main():
    """CLI entry point."""
    import argparse

    parser = argparse.ArgumentParser(description="Generate slides from library templates")
    parser.add_argument("--topic", required=True, help="Topic to search for")
    parser.add_argument("--content", required=True, help="User content as JSON")
    parser.add_argument("--output", required=True, help="Output .pptx path")
    parser.add_argument("--api-key", help="Perplexity API key")

    args = parser.parse_args()

    user_content = json.loads(args.content)

    generator = SlideGenerator(
        library_path=Path("/home/willard/document_skills_mcp/Slide Library"),
        api_key=args.api_key
    )

    result = generator.generate_slide(
        topic=args.topic,
        user_content=user_content,
        output_path=Path(args.output)
    )

    if result["success"]:
        print(f"\n✓ SUCCESS: {result['output_path']}")
    else:
        print(f"\n✗ FAILED: {result['error']}")


if __name__ == "__main__":
    main()
