#!/usr/bin/env python3
"""
Variable Detector - Code-Driven Component Classification

Identifies static vs variable text components in PowerPoint slides using regex patterns.
NO AI - purely code-driven pattern matching based on:
- Branding text (Foundever™, Confidential, etc.)
- Section numbers (1., 2., etc.)
- Variable patterns (client names, dates, metrics, percentages)

Part of Phase 2 of the Slide Library Integration System.
"""

import json
import re
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, asdict
from enum import Enum

from pptx import Presentation


class ComponentType(Enum):
    """Classification of slide components."""
    STATIC = "static"           # Never changes (branding, labels)
    VARIABLE = "variable"       # Changes per use (client names, dates)
    UNKNOWN = "unknown"         # Cannot determine


class VariableType(Enum):
    """Types of variable content."""
    CLIENT_NAME = "client_name"
    DATE = "date"
    YEAR = "year"
    PERCENTAGE = "percentage"
    NUMBER = "number"
    METRIC = "metric"
    CURRENCY = "currency"
    PHONE = "phone"
    EMAIL = "email"
    URL = "url"
    LOCATION = "location"


@dataclass
class ComponentClassification:
    """Result of classifying a text component."""
    text: str
    component_type: ComponentType
    variable_type: Optional[VariableType] = None
    confidence: float = 1.0
    pattern_matched: Optional[str] = None
    replacement_hint: Optional[str] = None


class VariableDetector:
    """
    Code-driven variable detector using regex patterns.
    Classifies slide text components as static or variable.
    """

    # Static patterns - text that never changes
    STATIC_PATTERNS = [
        # Branding
        (r'^Foundever[™®]?$', "branding"),
        (r'^Confidential\s*(&|and)?\s*Proprietary$', "branding"),
        (r'^©.*Foundever', "branding"),

        # Section headers and numbers
        (r'^\d+\.$', "section_number"),            # "1.", "2."
        (r'^\d+\.\d+$', "section_number"),         # "1.1", "2.3"
        (r'^Section\s+\d+', "section_label"),
        (r'^Part\s+\d+', "section_label"),
        (r'^Step\s+\d+', "section_label"),

        # Common labels
        (r'^(Overview|Introduction|Summary|Conclusion)$', "section_label"),
        (r'^(Key\s+)?(Benefits|Features|Capabilities|Highlights)$', "section_label"),
        (r'^(Our\s+)?(Approach|Solution|Strategy|Methodology)$', "section_label"),
        (r'^(Why\s+)?Foundever(\?)?$', "section_label"),

        # Decorative/formatting
        (r'^[•●○▪▫–—]$', "bullet"),
        (r'^[\|\-–—]+$', "separator"),
        (r'^\s*$', "whitespace"),
    ]

    # Variable patterns - text that changes per use
    VARIABLE_PATTERNS = [
        # Client/company names
        (r'\b(Bank|Client|Company)\s+\d+\b', VariableType.CLIENT_NAME, "bank_code"),
        (r'\b[A-Z][a-z]+\s+(Bank|Corp|Inc|LLC|Ltd|Group|Financial|Insurance)\b', VariableType.CLIENT_NAME, "company_name"),
        (r'\b(for|with|@)\s+[A-Z][a-zA-Z\s&]+(?=\s|$)', VariableType.CLIENT_NAME, "client_context"),

        # Dates
        (r'\b\d{4}-\d{2}-\d{2}\b', VariableType.DATE, "iso_date"),
        (r'\b\d{1,2}/\d{1,2}/\d{2,4}\b', VariableType.DATE, "slash_date"),
        (r'\b(January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},?\s+\d{4}\b', VariableType.DATE, "month_date"),
        (r'\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\.?\s+\d{1,2},?\s+\d{4}\b', VariableType.DATE, "month_abbr_date"),

        # Years
        (r'\b(20\d{2}|19\d{2})\b', VariableType.YEAR, "year"),
        (r'\b(FY|CY|Q[1-4])\s*\d{2,4}\b', VariableType.YEAR, "fiscal_year"),

        # Percentages
        (r'\b\d+(\.\d+)?%', VariableType.PERCENTAGE, "percentage"),
        (r'\b\d+(\.\d+)?\s*percent\b', VariableType.PERCENTAGE, "percentage_text"),

        # Numbers and metrics
        (r'\b\d{1,3}(,\d{3})+(\.\d+)?\b', VariableType.NUMBER, "formatted_number"),
        (r'\b\d+(\.\d+)?[KMB]\b', VariableType.NUMBER, "abbreviated_number"),
        (r'\b\d+(\.\d+)?\s*(calls|tickets|hours|days|months|years|agents|seats)\b', VariableType.METRIC, "metric_with_unit"),

        # Currency
        (r'\$\d{1,3}(,\d{3})*(\.\d{2})?', VariableType.CURRENCY, "dollar_amount"),
        (r'€\d{1,3}(,\d{3})*(\.\d{2})?', VariableType.CURRENCY, "euro_amount"),
        (r'£\d{1,3}(,\d{3})*(\.\d{2})?', VariableType.CURRENCY, "pound_amount"),

        # Contact info
        (r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b', VariableType.PHONE, "phone_us"),
        (r'\b[+]\d{1,3}\s*\d{3,}\b', VariableType.PHONE, "phone_intl"),
        (r'\b[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}\b', VariableType.EMAIL, "email"),
        (r'\bhttps?://[^\s]+\b', VariableType.URL, "url"),

        # Locations
        (r'\b[A-Z][a-z]+,\s*[A-Z]{2}\b', VariableType.LOCATION, "city_state"),
        (r'\b[A-Z][a-z]+,\s*[A-Z][a-z]+\b', VariableType.LOCATION, "city_country"),
    ]

    def __init__(self):
        """Initialize the variable detector."""
        self.compiled_static = [
            (re.compile(pattern, re.IGNORECASE), label)
            for pattern, label in self.STATIC_PATTERNS
        ]
        self.compiled_variable = [
            (re.compile(pattern, re.IGNORECASE), var_type, label)
            for pattern, var_type, label in self.VARIABLE_PATTERNS
        ]

    def classify_text(self, text: str) -> ComponentClassification:
        """
        Classify a text string as static or variable.

        Args:
            text: Text string to classify

        Returns:
            ComponentClassification with type and metadata
        """
        text = text.strip()

        # Empty text is static
        if not text:
            return ComponentClassification(
                text=text,
                component_type=ComponentType.STATIC,
                confidence=1.0,
                pattern_matched="empty"
            )

        # Check static patterns first (higher priority)
        for pattern, label in self.compiled_static:
            if pattern.match(text):
                return ComponentClassification(
                    text=text,
                    component_type=ComponentType.STATIC,
                    confidence=1.0,
                    pattern_matched=label
                )

        # Check variable patterns
        for pattern, var_type, label in self.compiled_variable:
            match = pattern.search(text)
            if match:
                return ComponentClassification(
                    text=text,
                    component_type=ComponentType.VARIABLE,
                    variable_type=var_type,
                    confidence=0.9,  # High confidence for regex match
                    pattern_matched=label,
                    replacement_hint=match.group(0)
                )

        # Heuristics for unknown text
        # Short text (< 5 words) with title case = likely label (static)
        words = text.split()
        if len(words) <= 5 and text[0].isupper():
            return ComponentClassification(
                text=text,
                component_type=ComponentType.STATIC,
                confidence=0.7,
                pattern_matched="short_title_case"
            )

        # Long text (> 10 words) = likely content (variable)
        if len(words) > 10:
            return ComponentClassification(
                text=text,
                component_type=ComponentType.VARIABLE,
                variable_type=None,
                confidence=0.6,
                pattern_matched="long_text"
            )

        # Default to unknown
        return ComponentClassification(
            text=text,
            component_type=ComponentType.UNKNOWN,
            confidence=0.5
        )

    def analyze_slide(self, pptx_path: Path, slide_idx: int = 0) -> Dict[str, Any]:
        """
        Analyze a slide and classify all text components.

        Args:
            pptx_path: Path to .pptx file
            slide_idx: Slide index (default 0)

        Returns:
            Analysis dictionary with classified components
        """
        prs = Presentation(str(pptx_path))

        if slide_idx >= len(prs.slides):
            raise ValueError(f"Slide index {slide_idx} out of range (max: {len(prs.slides) - 1})")

        slide = prs.slides[slide_idx]

        analysis = {
            "slide_file": str(pptx_path),
            "slide_index": slide_idx,
            "components": [],
            "statistics": {
                "total_components": 0,
                "static_count": 0,
                "variable_count": 0,
                "unknown_count": 0,
                "variable_types": {}
            }
        }

        # Analyze each shape with text
        for shape_idx, shape in enumerate(slide.shapes):
            if not hasattr(shape, "text_frame"):
                continue

            text = shape.text.strip()
            if not text:
                continue

            # Classify the text
            classification = self.classify_text(text)

            # Add to analysis
            component = {
                "shape_index": shape_idx,
                "text": text,
                "classification": {
                    "type": classification.component_type.value,
                    "variable_type": classification.variable_type.value if classification.variable_type else None,
                    "confidence": classification.confidence,
                    "pattern": classification.pattern_matched,
                    "replacement_hint": classification.replacement_hint
                }
            }

            analysis["components"].append(component)

            # Update statistics
            analysis["statistics"]["total_components"] += 1

            if classification.component_type == ComponentType.STATIC:
                analysis["statistics"]["static_count"] += 1
            elif classification.component_type == ComponentType.VARIABLE:
                analysis["statistics"]["variable_count"] += 1

                if classification.variable_type:
                    var_type_key = classification.variable_type.value
                    analysis["statistics"]["variable_types"][var_type_key] = \
                        analysis["statistics"]["variable_types"].get(var_type_key, 0) + 1
            else:
                analysis["statistics"]["unknown_count"] += 1

        return analysis

    def analyze_slide_package(self, package_dir: Path) -> Dict[str, Any]:
        """
        Analyze a slide package (extracted by slide_package_extractor).

        Args:
            package_dir: Directory containing slide package

        Returns:
            Analysis dictionary
        """
        structure_path = package_dir / "slide_structure.json"

        if not structure_path.exists():
            raise FileNotFoundError(f"Slide structure not found: {structure_path}")

        with open(structure_path, 'r', encoding='utf-8') as f:
            structure = json.load(f)

        analysis = {
            "package_dir": str(package_dir),
            "components": [],
            "statistics": {
                "total_components": 0,
                "static_count": 0,
                "variable_count": 0,
                "unknown_count": 0,
                "variable_types": {}
            }
        }

        # Analyze text from each component
        for component in structure.get("components", []):
            # Check if component has text content
            content_type = component.get("content_type", "")
            if content_type != "text":
                continue

            # Get text - could be in "text" field or "paragraphs"
            text_content = component.get("text", "")

            if text_content and text_content.strip():
                # Process the main text field
                classification = self.classify_text(text_content)

                analysis["components"].append({
                    "component_index": component.get("index"),
                    "text": text_content,
                    "classification": {
                        "type": classification.component_type.value,
                        "variable_type": classification.variable_type.value if classification.variable_type else None,
                        "confidence": classification.confidence,
                        "pattern": classification.pattern_matched,
                        "replacement_hint": classification.replacement_hint
                    }
                })

                self._update_statistics(analysis["statistics"], classification)

            # Also process paragraphs if available
            for paragraph in component.get("paragraphs", []):
                para_text = paragraph.get("text", "").strip()
                if not para_text:
                    continue

                classification = self.classify_text(para_text)

                analysis["components"].append({
                    "component_index": component.get("index"),
                    "text": para_text,
                    "paragraph_level": paragraph.get("level", 0),
                    "classification": {
                        "type": classification.component_type.value,
                        "variable_type": classification.variable_type.value if classification.variable_type else None,
                        "confidence": classification.confidence,
                        "pattern": classification.pattern_matched,
                        "replacement_hint": classification.replacement_hint
                    }
                })

                self._update_statistics(analysis["statistics"], classification)

        return analysis

    def _update_statistics(self, stats: Dict, classification: ComponentClassification):
        """Update statistics with a new classification."""
        stats["total_components"] += 1

        if classification.component_type == ComponentType.STATIC:
            stats["static_count"] += 1
        elif classification.component_type == ComponentType.VARIABLE:
            stats["variable_count"] += 1

            if classification.variable_type:
                var_type_key = classification.variable_type.value
                stats["variable_types"][var_type_key] = \
                    stats["variable_types"].get(var_type_key, 0) + 1
        else:
            stats["unknown_count"] += 1


def main():
    """CLI entry point for the variable detector."""
    import argparse

    parser = argparse.ArgumentParser(
        description="Detect variable components in PowerPoint slides"
    )
    parser.add_argument(
        "--input",
        type=Path,
        required=True,
        help="Path to .pptx file or slide package directory"
    )
    parser.add_argument(
        "--slide",
        type=int,
        default=0,
        help="Slide index (default: 0)"
    )
    parser.add_argument(
        "--package",
        action="store_true",
        help="Input is a slide package directory"
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Output JSON file path"
    )

    args = parser.parse_args()

    # Create detector
    detector = VariableDetector()

    # Analyze
    if args.package:
        print(f"Analyzing slide package: {args.input}")
        analysis = detector.analyze_slide_package(args.input)
    else:
        print(f"Analyzing slide: {args.input} (slide {args.slide})")
        analysis = detector.analyze_slide(args.input, args.slide)

    # Print results
    print()
    print("=" * 60)
    print("VARIABLE DETECTION RESULTS")
    print("=" * 60)
    print()

    stats = analysis["statistics"]
    print(f"Total components: {stats['total_components']}")
    print(f"Static: {stats['static_count']} ({stats['static_count']/stats['total_components']*100:.1f}%)")
    print(f"Variable: {stats['variable_count']} ({stats['variable_count']/stats['total_components']*100:.1f}%)")
    print(f"Unknown: {stats['unknown_count']} ({stats['unknown_count']/stats['total_components']*100:.1f}%)")
    print()

    if stats['variable_types']:
        print("Variable types found:")
        for var_type, count in sorted(stats['variable_types'].items(), key=lambda x: x[1], reverse=True):
            print(f"  {var_type}: {count}")
        print()

    # Show sample components
    print("Sample components:")
    print("-" * 60)
    for component in analysis["components"][:10]:
        text = component["text"][:50] + "..." if len(component["text"]) > 50 else component["text"]
        classification = component["classification"]
        print(f"[{classification['type']}] {text}")
        if classification['variable_type']:
            print(f"  → {classification['variable_type']} (pattern: {classification['pattern']})")
    print()

    # Save output
    if args.output:
        with open(args.output, 'w', encoding='utf-8') as f:
            json.dump(analysis, f, indent=2, ensure_ascii=False)
        print(f"Analysis saved to: {args.output}")


if __name__ == "__main__":
    main()
