"""Run the chains from the command line:  python test_chains.py samples/workflow_update.txt"""

import sys
from pathlib import Path

from chains import process_email

sys.stdout.reconfigure(encoding="utf-8")  # Windows consoles default to cp1252

path = Path(sys.argv[1] if len(sys.argv) > 1 else "samples/workflow_update.txt")
result = process_email(path.read_text(encoding="utf-8"))

print("=== SUMMARY ===")
print(result["summary"])
print("\n=== REPLIES ===")
for tone, text in result["replies"].items():
    print(f"\n--- {tone} ---\n{text}")
