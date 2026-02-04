#!/usr/bin/env python3
"""Unpack and format XML contents of Office files (.docx, .pptx, .xlsx)"""

import random
import sys
import zipfile
from pathlib import Path

import defusedxml.minidom


# Get command line arguments
assert len(sys.argv) == 3, "Usage: python unpack.py <office_file> <output_dir>"
input_file, output_dir = sys.argv[1], sys.argv[2]

# Extract and format
output_path = Path(output_dir).resolve()
output_path.mkdir(parents=True, exist_ok=True)

# Safe extraction to prevent ZIP slip vulnerability
with zipfile.ZipFile(input_file) as zf:
    for member in zf.namelist():
        # Resolve member path
        member_path = (output_path / member).resolve()

        # Ensure it's within output directory
        try:
            member_path.relative_to(output_path)
        except ValueError:
            print(
                f"ERROR: Unsafe ZIP member detected (path traversal): {member}",
                file=sys.stderr,
            )
            sys.exit(1)

        # Extract individual file
        zf.extract(member, output_path)

# Pretty print all XML files
xml_files = list(output_path.rglob("*.xml")) + list(output_path.rglob("*.rels"))
for xml_file in xml_files:
    content = xml_file.read_text(encoding="utf-8")
    dom = defusedxml.minidom.parseString(content)
    xml_file.write_bytes(dom.toprettyxml(indent="  ", encoding="ascii"))

# For .docx files, suggest an RSID for tracked changes
if input_file.endswith(".docx"):
    suggested_rsid = "".join(random.choices("0123456789ABCDEF", k=8))
    print(f"Suggested RSID for edit session: {suggested_rsid}")
