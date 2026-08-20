"""
Runs Stage 1 through Stage 5 in order, so you only run ONE file to get
output/final_output.docx, instead of running each stage script by hand.

Stage 6 (validation) is deliberately left OUT of this list - it's a
separate, optional sanity check you can run any time on its own
(python3 stage6_validate.py). It never touches the .docx, so leaving it
out here doesn't change what file you get, only whether you also see the
"is this trustworthy" report alongside it.
"""

import subprocess
import sys

STAGES = [
    "stage1_extract_schema.py",
    "stage2_extract_chunks.py",
    "stage3_match.py",
    "stage4_assemble.py",
    "stage5_render.py",
]

for stage in STAGES:
    # flush=True: without it, this print sits in this script's own output
    # buffer and doesn't actually reach the terminal until later, while each
    # subprocess's output below flushes on its own - so the headers were
    # showing up after the very output they're meant to introduce.
    print(f"\n=== {stage} ===", flush=True)
    # sys.executable, not just "python3" - guarantees we use the SAME Python
    # (and same venv) that's running this script, not whatever "python3"
    # happens to resolve to on the system PATH.
    result = subprocess.run([sys.executable, stage])
    if result.returncode != 0:
        print(f"\n{stage} failed - stopping before producing the output file.")
        sys.exit(1)

print("\nDone - output/final_output.docx is ready.")
