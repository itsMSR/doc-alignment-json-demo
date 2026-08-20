"""
Stage 3 - For every chunk pulled out of the messy file, figure out which
schema section (from the format file) it actually belongs to.

Two tiers, cheapest first:
  Tier A (difflib):   spelling-based comparison - catches headings worded
                       almost the same as the target section.
  Tier B (embeddings): meaning-based comparison using a small pretrained
                       model - catches headings that mean the same thing
                       but share no spelling with the target at all
                       (e.g. "About the App" -> "Overview"). This is what
                       actually generalizes to headings nobody has seen
                       before, which a hardcoded synonym table can't do -
                       real SAP-generated documents will use wording we
                       haven't anticipated, and this is the tier that
                       handles that.
"""

import json
import difflib
from sentence_transformers import SentenceTransformer, util

SCHEMA_FILE = "output/schema.json"
CHUNKS_FILE = "output/chunks.json"
OUTPUT_FILE = "output/mapping.json"

DIFFLIB_THRESHOLD = 0.5
EMBEDDING_THRESHOLD = 0.35


def difflib_best_match(heading, sections):
    best_section, best_score = None, 0.0
    for section in sections:
        score = difflib.SequenceMatcher(None, heading.lower(), section.lower()).ratio()
        if score > best_score:
            best_section, best_score = section, score
    return best_section, best_score


def embedding_best_match(heading, sections, section_vectors, model):
    # converts headings into embeddings
    heading_vector = model.encode(heading, convert_to_tensor=True)  
    # cosine similarity
    scores = util.cos_sim(heading_vector, section_vectors)[0]
    
    best_index = int(scores.argmax())
    return sections[best_index], float(scores[best_index])


if __name__ == "__main__":
    with open(SCHEMA_FILE) as f:
        sections = json.load(f)
    with open(CHUNKS_FILE) as f:
        chunks = json.load(f)

    model = SentenceTransformer("all-MiniLM-L6-v2")
    section_vectors = model.encode(sections, convert_to_tensor=True)

    mapping = {}      # section name -> {"chunk": ..., "score": ...}
    unmatched = []
    collisions = []   # two chunks both matched the same section - who won, who lost, and why

    for chunk in chunks:
        heading = chunk["heading"]

        if not chunk["blocks"]:
            continue

        section, score = difflib_best_match(heading, sections)

        if score < DIFFLIB_THRESHOLD:
            section, score = embedding_best_match(heading, sections, section_vectors, model)

        if score < EMBEDDING_THRESHOLD:
            unmatched.append(heading)
            continue
        
        #is there is an existing chunk that is matched with the same section 
        existing = mapping.get(section)
        if existing is not None and existing["score"] >= score:
            unmatched.append(heading)
            collisions.append({
                "section": section,
                "kept": existing["chunk"]["heading"], "kept_score": existing["score"],
                "displaced": heading, "displaced_score": score,
            })
            continue
        if existing is not None:
            unmatched.append(existing["chunk"]["heading"])
            collisions.append({
                "section": section,
                "kept": heading, "kept_score": score,
                "displaced": existing["chunk"]["heading"], "displaced_score": existing["score"],
            })

        mapping[section] = {"chunk": chunk, "score": score}

    #this will create a dictionary with section as key and chunks as value
    mapping = {section: entry["chunk"] for section, entry in mapping.items()}

    with open(OUTPUT_FILE, "w") as f:
        json.dump({"mapping": mapping, "unmatched": unmatched, "collisions": collisions}, f, indent=2)
    print(f"Saved to {OUTPUT_FILE}")
