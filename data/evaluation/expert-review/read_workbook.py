"""Read a filled expert review workbook back into JSON, one entry per answered row.

python data/evaluation/expert-review/read_workbook.py FILLED.xlsx [--output answers.json]
"""

import argparse
import json
from pathlib import Path

from openpyxl import load_workbook

SHEETS = {
    "1 Endings": "endings",
    "2 Old documents": "old",
    "3 Essential provisions": "cases",
    "4 Graded answers": "answers",
}


def read(path: Path) -> list[dict]:
    book = load_workbook(path, read_only=True)
    answers = []
    for name, section in SHEETS.items():
        rows = list(book[name].iter_rows(min_row=2, values_only=True))
        headers = list(rows[0])
        choice, note = len(headers) - 2, len(headers) - 1
        for row in rows[1:]:
            if row[0] is None or (row[choice] is None and row[note] is None):
                continue
            answers.append(
                {"section": section, "item": row[0], "answer": row[choice], "note": row[note]}
            )
    return answers


def main() -> None:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("workbook", type=Path)
    parser.add_argument("--output", type=Path)
    arguments = parser.parse_args()
    text = json.dumps(read(arguments.workbook), ensure_ascii=False, indent=2)
    if arguments.output:
        arguments.output.write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
