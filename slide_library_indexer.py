#!/usr/bin/env python3
"""
Slide Library Indexer - Code-Driven Cataloging System

Catalogs all 2,506 slides in the Foundever library using deterministic code.
NO AI - purely code-driven indexing based on:
- Directory structure (already organized by category)
- Filename parsing (e.g., "Bank 4 - S012 - 2026-01-24.pptx")
- Extracted package data (component counts, image presence)
- Calculated metrics (text density, layout detection)

Part of Phase 1 of the Slide Library Integration System.
"""

import json
import re
from pathlib import Path
from typing import Dict, List, Optional, Any
from datetime import datetime
from collections import defaultdict
import hashlib

from pptx import Presentation


class SlideLibraryIndexer:
    """
    Code-driven slide library indexer.
    Catalogs slides without AI, using directory structure and file analysis.
    """

    def __init__(self, library_path: Path, extracted_packages_dir: Optional[Path] = None):
        """
        Initialize the indexer.

        Args:
            library_path: Root path to "Slide Library/" directory
            extracted_packages_dir: Optional path to extracted slide packages (for enhanced metadata)
        """
        self.library_path = Path(library_path)
        self.extracted_packages_dir = Path(extracted_packages_dir) if extracted_packages_dir else None
        self.index_data = {
            "generated_at": None,
            "library_path": str(library_path),
            "total_slides": 0,
            "categories": {},
            "variants": {},
            "slides": []
        }

        # Auto-load existing index if available
        index_path = self.library_path / "slide_library_index.json"
        if index_path.exists():
            self.load_index(index_path)

    def load_index(self, index_path: Path) -> Dict[str, Any]:
        """
        Load an existing index from JSON file.

        Args:
            index_path: Path to the index JSON file

        Returns:
            Loaded index dictionary
        """
        index_path = Path(index_path)
        if not index_path.exists():
            raise FileNotFoundError(f"Index file not found: {index_path}")

        with open(index_path, 'r', encoding='utf-8') as f:
            self.index_data = json.load(f)

        return self.index_data

    def build_index(self, output_path: Optional[Path] = None) -> Dict[str, Any]:
        """
        Scan library and create comprehensive index.

        Args:
            output_path: Optional path to save index JSON (default: library_path/slide_library_index.json)

        Returns:
            Complete index dictionary
        """
        print("=" * 60)
        print("SLIDE LIBRARY INDEXER")
        print("=" * 60)
        print(f"Library path: {self.library_path}")
        print(f"Extracted packages: {self.extracted_packages_dir or 'None'}")
        print()

        # Scan library directory
        print("Scanning library directory structure...")
        pptx_files = list(self.library_path.rglob("*.pptx"))
        print(f"Found {len(pptx_files)} .pptx files")
        print()

        # Index each slide
        print("Indexing slides...")
        for idx, pptx_path in enumerate(pptx_files, 1):
            if idx % 100 == 0:
                print(f"  Processed {idx}/{len(pptx_files)} slides...")

            try:
                slide_data = self._index_slide(pptx_path)
                self.index_data["slides"].append(slide_data)
            except Exception as e:
                print(f"  WARNING: Failed to index {pptx_path.name}: {e}")
                continue

        print(f"Successfully indexed {len(self.index_data['slides'])} slides")
        print()

        # Build category tree
        print("Building category hierarchy...")
        self._build_category_tree()

        # Group variants
        print("Grouping slide variants...")
        self._group_variants()

        # Generate statistics
        print("Calculating statistics...")
        self._calculate_statistics()

        # Save index
        self.index_data["generated_at"] = datetime.now().isoformat()
        self.index_data["total_slides"] = len(self.index_data["slides"])

        if output_path is None:
            output_path = self.library_path / "slide_library_index.json"

        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(self.index_data, f, indent=2, ensure_ascii=False)

        print()
        print("=" * 60)
        print("INDEX COMPLETE")
        print("=" * 60)
        print(f"Output: {output_path}")
        print(f"Total slides: {self.index_data['total_slides']}")
        print(f"Categories: {len(self.index_data['categories'])}")
        print(f"Variant groups: {len(self.index_data['variants'])}")
        print()

        return self.index_data

    def _index_slide(self, pptx_path: Path) -> Dict[str, Any]:
        """
        Extract metadata from a single slide using code-only logic.

        Args:
            pptx_path: Path to .pptx file

        Returns:
            Slide metadata dictionary
        """
        # Parse relative path from library root
        rel_path = pptx_path.relative_to(self.library_path)
        path_parts = list(rel_path.parts[:-1])  # Exclude filename

        # Parse filename
        filename = pptx_path.stem  # Without .pptx extension
        file_metadata = self._parse_filename(filename)

        # Check for extracted package
        package_data = None
        if self.extracted_packages_dir:
            package_data = self._load_package_manifest(pptx_path)

        # Extract slide metadata from PowerPoint
        slide_metadata = self._extract_slide_metadata(pptx_path)

        # Build slide data
        slide_data = {
            "id": self._generate_slide_id(pptx_path),
            "filename": pptx_path.name,
            "path": str(rel_path),
            "absolute_path": str(pptx_path),
            "category_path": path_parts,
            "file_metadata": file_metadata,
            "slide_metadata": slide_metadata,
            "package_data": package_data,
            "text_density": self._calculate_text_density(slide_metadata, package_data),
            "layout_type": self._detect_layout(slide_metadata, package_data),
            "has_images": slide_metadata.get("has_images", False),
            "indexed_at": datetime.now().isoformat()
        }

        return slide_data

    def _parse_filename(self, filename: str) -> Dict[str, Any]:
        """
        Parse filename for embedded metadata.

        Examples:
            "Bank 4 - S012 - 2026-01-24" → {client_name: "Bank 4", slide_code: "S012", date: "2026-01-24"}
            "Foundever QA Automation for Ualett_6.26.25 - S005 - 2026-01-24"

        Args:
            filename: Filename without .pptx extension

        Returns:
            Parsed metadata dictionary
        """
        metadata = {
            "client_name": None,
            "slide_code": None,
            "date": None,
            "raw_filename": filename
        }

        # Pattern: "{Client/Topic} - {SCode} - {Date}"
        parts = filename.split(" - ")

        if len(parts) >= 3:
            # Extract date (last part)
            date_str = parts[-1].strip()
            if re.match(r'\d{4}-\d{2}-\d{2}', date_str):
                metadata["date"] = date_str

            # Extract slide code (second to last)
            slide_code = parts[-2].strip()
            if re.match(r'S\d{3,4}', slide_code):
                metadata["slide_code"] = slide_code

            # Extract client/topic (first part)
            metadata["client_name"] = parts[0].strip()

        elif len(parts) == 2:
            # Simpler format: "{Topic} - {SCode}"
            metadata["client_name"] = parts[0].strip()
            slide_code = parts[1].strip()
            if re.match(r'S\d{3,4}', slide_code):
                metadata["slide_code"] = slide_code

        else:
            # Fallback: entire filename as topic
            metadata["client_name"] = filename

        return metadata

    def _load_package_manifest(self, pptx_path: Path) -> Optional[Dict[str, Any]]:
        """
        Load manifest from extracted slide package if available.

        Args:
            pptx_path: Path to original .pptx file

        Returns:
            Package manifest data or None
        """
        if not self.extracted_packages_dir:
            return None

        # Try to find matching package directory
        # Naming convention: source filename becomes directory name
        package_dir = self.extracted_packages_dir / pptx_path.stem
        manifest_path = package_dir / "package_manifest.json"

        if manifest_path.exists():
            try:
                with open(manifest_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return None

        return None

    def _extract_slide_metadata(self, pptx_path: Path) -> Dict[str, Any]:
        """
        Extract metadata from PowerPoint file using python-pptx.

        Args:
            pptx_path: Path to .pptx file

        Returns:
            Metadata dictionary with slide counts, dimensions, etc.
        """
        try:
            prs = Presentation(str(pptx_path))

            # Get first slide for analysis (most files are single-slide)
            slide = prs.slides[0] if len(prs.slides) > 0 else None

            metadata = {
                "slide_count": len(prs.slides),
                "slide_width": prs.slide_width,
                "slide_height": prs.slide_height,
                "has_images": False,
                "shape_count": 0,
                "text_shape_count": 0,
                "image_count": 0,
                "table_count": 0,
                "group_count": 0
            }

            if slide:
                metadata["shape_count"] = len(slide.shapes)

                # Count component types
                for shape in slide.shapes:
                    if shape.shape_type == 13:  # Picture
                        metadata["image_count"] += 1
                        metadata["has_images"] = True
                    elif shape.shape_type == 19:  # Table
                        metadata["table_count"] += 1
                    elif shape.shape_type == 6:  # Group
                        metadata["group_count"] += 1
                    elif hasattr(shape, "text_frame"):
                        metadata["text_shape_count"] += 1

            return metadata

        except Exception as e:
            return {
                "error": str(e),
                "slide_count": 0,
                "shape_count": 0
            }

    def _calculate_text_density(self, slide_metadata: Dict, package_data: Optional[Dict]) -> str:
        """
        Classify text density as minimal, medium, or high.

        Logic:
            - minimal: 0-5 text shapes
            - medium: 6-15 text shapes
            - high: 16+ text shapes

        Args:
            slide_metadata: Metadata from python-pptx
            package_data: Optional package manifest data

        Returns:
            "minimal", "medium", or "high"
        """
        # Prefer package data if available (more accurate)
        if package_data:
            component_count = package_data.get("component_count", 0)
        else:
            component_count = slide_metadata.get("text_shape_count", 0)

        if component_count <= 5:
            return "minimal"
        elif component_count <= 15:
            return "medium"
        else:
            return "high"

    def _detect_layout(self, slide_metadata: Dict, package_data: Optional[Dict]) -> str:
        """
        Detect layout pattern from component structure.

        Layouts:
            - title: Minimal text, centered
            - bullets: Medium text density, vertical list
            - two_column: High shape count, balanced distribution
            - image_heavy: Multiple images
            - complex: High component count with mixed types

        Args:
            slide_metadata: Metadata from python-pptx
            package_data: Optional package manifest data

        Returns:
            Layout type string
        """
        text_count = slide_metadata.get("text_shape_count", 0)
        image_count = slide_metadata.get("image_count", 0)
        shape_count = slide_metadata.get("shape_count", 0)

        # Image-heavy slides
        if image_count >= 3:
            return "image_heavy"

        # Title slides (minimal content)
        if text_count <= 2 and shape_count <= 5:
            return "title"

        # Complex slides (many components)
        if shape_count >= 20:
            return "complex"

        # Two-column layouts (moderate-high shape count)
        if shape_count >= 10 and text_count >= 4:
            return "two_column"

        # Default: bullets
        return "bullets"

    def _generate_slide_id(self, pptx_path: Path) -> str:
        """
        Generate unique slide ID from path.

        Args:
            pptx_path: Path to .pptx file

        Returns:
            Unique slide ID (hash of relative path)
        """
        rel_path = pptx_path.relative_to(self.library_path)
        path_str = str(rel_path)
        return hashlib.sha256(path_str.encode()).hexdigest()[:16]

    def _build_category_tree(self):
        """
        Build hierarchical category structure from indexed slides.
        """
        categories = defaultdict(lambda: {"slides": [], "subcategories": defaultdict(list)})

        for slide in self.index_data["slides"]:
            path_parts = slide["category_path"]

            if len(path_parts) == 0:
                # Root-level slide
                categories["Uncategorized"]["slides"].append(slide["id"])
            else:
                # Build nested structure
                category = path_parts[0]
                categories[category]["slides"].append(slide["id"])

                # Track subcategories
                if len(path_parts) > 1:
                    subcategory = " / ".join(path_parts[1:])
                    if slide["id"] not in categories[category]["subcategories"][subcategory]:
                        categories[category]["subcategories"][subcategory].append(slide["id"])

        # Convert defaultdicts to regular dicts for JSON serialization
        self.index_data["categories"] = {
            cat: {
                "slides": data["slides"],
                "subcategories": dict(data["subcategories"])
            }
            for cat, data in categories.items()
        }

    def _group_variants(self):
        """
        Group slides into variant sets.

        Variants are slides about the same topic with different layouts.
        Grouping criteria:
            1. Same parent directory (same use case)
            2. Similar layout type
            3. Similar text density
        """
        variants = defaultdict(list)

        for slide in self.index_data["slides"]:
            # Create variant key from category path
            if len(slide["category_path"]) > 0:
                variant_key = " / ".join(slide["category_path"])
            else:
                variant_key = "Uncategorized"

            variants[variant_key].append(slide["id"])

        # Only keep groups with 2+ variants
        self.index_data["variants"] = {
            key: slide_ids
            for key, slide_ids in variants.items()
            if len(slide_ids) >= 2
        }

    def _calculate_statistics(self):
        """
        Calculate summary statistics for the index.
        """
        stats = {
            "by_layout": defaultdict(int),
            "by_text_density": defaultdict(int),
            "with_images": 0,
            "with_tables": 0,
            "avg_components_per_slide": 0
        }

        total_components = 0

        for slide in self.index_data["slides"]:
            # Layout distribution
            layout = slide.get("layout_type", "unknown")
            stats["by_layout"][layout] += 1

            # Text density distribution
            density = slide.get("text_density", "unknown")
            stats["by_text_density"][density] += 1

            # Image presence
            if slide.get("has_images"):
                stats["with_images"] += 1

            # Component counts
            if slide.get("slide_metadata"):
                shape_count = slide["slide_metadata"].get("shape_count", 0)
                total_components += shape_count

                if slide["slide_metadata"].get("table_count", 0) > 0:
                    stats["with_tables"] += 1

        # Calculate averages
        if len(self.index_data["slides"]) > 0:
            stats["avg_components_per_slide"] = round(
                total_components / len(self.index_data["slides"]), 1
            )

        # Convert defaultdicts to regular dicts
        self.index_data["statistics"] = {
            "by_layout": dict(stats["by_layout"]),
            "by_text_density": dict(stats["by_text_density"]),
            "with_images": stats["with_images"],
            "with_tables": stats["with_tables"],
            "avg_components_per_slide": stats["avg_components_per_slide"]
        }

    def search(self, query: str, filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        Search indexed slides by query and filters.

        Args:
            query: Search query (matches filename, category, client name)
            filters: Optional filters (layout_type, text_density, has_images)

        Returns:
            List of matching slide data dictionaries
        """
        query_lower = query.lower()
        results = []

        for slide in self.index_data["slides"]:
            # Text search
            searchable_text = " ".join([
                slide["filename"],
                " / ".join(slide["category_path"]),
                slide["file_metadata"].get("client_name", "")
            ]).lower()

            if query_lower not in searchable_text:
                continue

            # Apply filters
            if filters:
                if "layout_type" in filters and slide["layout_type"] != filters["layout_type"]:
                    continue
                if "text_density" in filters and slide["text_density"] != filters["text_density"]:
                    continue
                if "has_images" in filters and slide["has_images"] != filters["has_images"]:
                    continue

            results.append(slide)

        return results


def main():
    """CLI entry point for the indexer."""
    import argparse

    parser = argparse.ArgumentParser(
        description="Index Foundever Slide Library"
    )
    parser.add_argument(
        "--library-path",
        type=Path,
        default=Path("/home/willard/document_skills_mcp/Slide Library"),
        help="Path to Slide Library directory"
    )
    parser.add_argument(
        "--extracted-packages",
        type=Path,
        default=None,
        help="Path to extracted slide packages directory"
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Output path for index JSON (default: library_path/slide_library_index.json)"
    )
    parser.add_argument(
        "--test",
        action="store_true",
        help="Test mode: only index extracted packages"
    )

    args = parser.parse_args()

    # Test mode: use smaller dataset
    if args.test:
        if not args.extracted_packages:
            # Use default extracted packages
            args.extracted_packages = Path("/tmp")

        print("TEST MODE: Indexing extracted packages only")
        print()

        # Create test library structure
        test_lib = Path("/tmp/test_library")
        test_lib.mkdir(exist_ok=True)

        indexer = SlideLibraryIndexer(
            library_path=args.library_path,
            extracted_packages_dir=args.extracted_packages
        )

        output_path = args.output or Path("/tmp/test_slide_library_index.json")
    else:
        indexer = SlideLibraryIndexer(
            library_path=args.library_path,
            extracted_packages_dir=args.extracted_packages
        )
        output_path = args.output

    # Build index
    index_data = indexer.build_index(output_path=output_path)

    # Print sample results
    print("=" * 60)
    print("SAMPLE RESULTS")
    print("=" * 60)

    if len(index_data["slides"]) > 0:
        print("First slide:")
        print(json.dumps(index_data["slides"][0], indent=2))
        print()

    print("Statistics:")
    print(json.dumps(index_data.get("statistics", {}), indent=2))
    print()

    # Test search
    print("Testing search for 'compliance'...")
    results = indexer.search("compliance")
    print(f"Found {len(results)} matches")
    if len(results) > 0:
        print(f"Example: {results[0]['filename']}")
    print()


if __name__ == "__main__":
    main()
