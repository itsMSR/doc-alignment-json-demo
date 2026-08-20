"""
Stage 2 - Read the UNSTRUCTURED file and turn it into chunks: one chunk per
heading, holding whatever content came with it.

This is where JSON input is a real win over .docx: in the .docx version we
had to guess where headings were (real Word "Heading" style, or - worse -
a heuristic guess based on line length/punctuation when there was no
formatting at all). Here, the JSON already says explicitly "heading": "..."
for every entry - there's nothing to detect or guess, so there's no
"confidence" problem the way there was for the .docx heuristic path.
"""

import json

UNSTRUCTURED_FILE = "samples/unstructured_file.json"
OUTPUT_FILE = "output/chunks.json"


def extract_chunks(unstructured_data):
    chunks = []
    for entry in unstructured_data:
        chunks.append({
            "heading": entry["heading"].strip(),
            "blocks": entry["content"],
            # Always "high" here, unlike the .docx heuristic version - the
            # heading came directly from the data, not from a guess.
            "confidence": "high (heading explicit in source JSON)",
        })
    return chunks


if __name__ == "__main__":
    with open(UNSTRUCTURED_FILE) as f:
        unstructured_data = json.load(f)

    chunks = extract_chunks(unstructured_data)

    print(f"Extracted {len(chunks)} chunks:")
    for c in chunks:
        print(f" - '{c['heading']}' ({len(c['blocks'])} content blocks)")

    with open(OUTPUT_FILE, "w") as f:
        json.dump(chunks, f, indent=2)
    print(f"\nSaved to {OUTPUT_FILE}")
