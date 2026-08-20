"""
Stage 1 - Read the FORMAT file and pull out the ordered list of section
names. This is the "shape" every future document must be reshaped into.

The format file is a full example document - each entry has a "heading" AND
real example "content" (paragraphs/bullets/tables), same shape as the
unstructured file. We only care about the "heading" of each entry here and
deliberately ignore "content" - the format file's job is to define the
ORDER of sections, not to supply content (that always comes from the
unstructured file, in Stage 2). No style/formatting guesswork needed either
way, since JSON tells us directly what each heading is.
"""

import json

FORMAT_FILE = "samples/format_file.json"
OUTPUT_FILE = "output/schema.json"


def extract_schema(format_data):
    return [entry["heading"] for entry in format_data]


if __name__ == "__main__":
    with open(FORMAT_FILE) as f:
        format_data = json.load(f)

    sections = extract_schema(format_data)

    print(f"Extracted {len(sections)} sections:")
    for s in sections:
        print(" -", s)

    with open(OUTPUT_FILE, "w") as f:
        json.dump(sections, f, indent=2)
    print(f"\nSaved to {OUTPUT_FILE}")
