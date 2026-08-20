"""
Stage 6 - Print a short summary so a human can sanity-check the result
before trusting it.
"""

import json

ASSEMBLED_FILE = "output/assembled.json"
MAPPING_FILE = "output/mapping.json"


if __name__ == "__main__":
    with open(ASSEMBLED_FILE) as f:
        assembled_data = json.load(f)
    with open(MAPPING_FILE) as f:
        data = json.load(f)

    assembled = assembled_data["sections"]
    dropped_sections = assembled_data["dropped"]
    unmatched = data["unmatched"]
    collisions = data.get("collisions", [])
    low_confidence_sections = [
        (s["heading"], s["source_heading"])
        for s in assembled
        if s.get("confidence") and s["confidence"].startswith("low")
    ]

    print("=== Validation Report ===")
    print(f"Sections in final output: {len(assembled)}")

    print(f"\nDropped sections (no matching content, excluded from output): {len(dropped_sections)}")
    for s in dropped_sections:
        print("  -", s)

    print(f"\nUnmatched chunks: {len(unmatched)}")
    for u in unmatched:
        print("  -", u)

    print(f"\nCollisions (two chunks matched the same section): {len(collisions)}")
    for c in collisions:
        print(f"  - '{c['section']}': kept '{c['kept']}' ({c['kept_score']:.2f}), "
              f"displaced '{c['displaced']}' ({c['displaced_score']:.2f})")

    print(f"\nLow-confidence sections (heading was guessed, not detected): {len(low_confidence_sections)}")
    for section_name, source_heading in low_confidence_sections:
        print(f"  - '{section_name}' (guessed from messy-file text: '{source_heading}')")

    if not dropped_sections and not unmatched and not collisions and not low_confidence_sections:
        print("\nAll sections filled, all chunks matched, no guessed headings. Looks clean.")
    else:
        print("\nReview needed before trusting this output.")
