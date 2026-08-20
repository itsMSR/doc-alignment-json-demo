"""
Stage 5 - Take the reordered sections and produce a real .docx file. Input
is JSON all the way through Stage 4; this is the one stage that still needs
python-docx, because the OUTPUT format is still .docx.
"""

import json
from docx import Document

ASSEMBLED_FILE = "output/assembled.json"
OUTPUT_FILE = "output/final_output.docx"


def render(assembled, output_path):
    doc = Document()

    for section in assembled:
        doc.add_heading(section["heading"], level=1)

        for block in section["blocks"]:
            block_type = block["type"]

            if block_type == "paragraph":
                doc.add_paragraph(block["text"])

            elif block_type == "bullets":
                for item in block["items"]:
                    doc.add_paragraph(item, style="List Bullet")

            elif block_type == "numbered":
                for item in block["items"]:
                    doc.add_paragraph(item, style="List Number")

            elif block_type == "table":
                rows = block["rows"]
                table = doc.add_table(rows=len(rows), cols=len(rows[0]))
                table.style = "Light Grid Accent 1"
                for r, row_values in enumerate(rows):
                    for c, value in enumerate(row_values):
                        table.cell(r, c).text = value

            else:
                # Previously this just silently did nothing for any type we
                # didn't recognize - which is exactly how a table could go
                # missing with zero error message. Now it says so instead.
                print(f"WARNING  unrecognized block type '{block_type}' in section "
                      f"'{section['heading']}' - this content was skipped, not rendered.")

    doc.save(output_path)


if __name__ == "__main__":
    with open(ASSEMBLED_FILE) as f:
        data = json.load(f)

    render(data["sections"], OUTPUT_FILE)
    print(f"Wrote {OUTPUT_FILE}")
