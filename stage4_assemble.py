"""
Stage 4 - Reorder the matched chunks into the SCHEMA's order (not the order
they appeared in the messy file). Sections with no matching content are
DROPPED entirely - not written to the output as an empty heading - since a
heading with nothing under it in the final document isn't useful. They're
still tracked separately (in "dropped") so Stage 6 can report them; they
just don't show up as bare headings in the actual .docx.
"""

import json

SCHEMA_FILE = "output/schema.json"
MAPPING_FILE = "output/mapping.json"
OUTPUT_FILE = "output/assembled.json"


if __name__ == "__main__":
    with open(SCHEMA_FILE) as f:
        sections = json.load(f)
    with open(MAPPING_FILE) as f:
        data = json.load(f)

    mapping = data["mapping"]
    unmatched = data["unmatched"]

    assembled = []
    dropped = []
    
    # section actually has the ordered list 
    # so if take the sections one by one and the chunks this way we'll be able to re-aarange
    # the chunks in the same order
    for section in sections:
        chunk = mapping.get(section)

        if chunk is None:
            print(f"WARNING  section '{section}' has no matching content - dropping it from output")
            dropped.append(section)
            continue

        # With JSON input every chunk's confidence is "high" (Stage 2
        # never guesses the heading), but we keep passing it through
        # rather than hardcoding it here - if a lower-confidence source
        # ever gets mixed in upstream, this still reports it correctly.
        assembled.append({
            "heading": section,
            "blocks": chunk["blocks"],
            "source_heading": chunk["heading"],
            "confidence": chunk.get("confidence", "unknown"),
        })

    if unmatched:
        print(f"\n{len(unmatched)} chunk(s) from the messy file were never placed:")
        for heading in unmatched:
            print(" -", heading)

    with open(OUTPUT_FILE, "w") as f:
        json.dump({"sections": assembled, "dropped": dropped}, f, indent=2)
    print(f"\nSaved to {OUTPUT_FILE}")
