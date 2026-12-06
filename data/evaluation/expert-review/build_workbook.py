"""Build the expert review as an Excel workbook, for an expert outside the claude.ai organization.

    python data/evaluation/expert-review/build_workbook.py [--output PATH]

Same content and choices as index.html, from packet.json. The model judge's grades are left out, so
they cannot influence the expert. Read the filled workbook back with read_workbook.py.
"""

import argparse
import json
from datetime import date
from pathlib import Path

from openpyxl import Workbook
from openpyxl.cell.cell import ILLEGAL_CHARACTERS_RE
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

HERE = Path(__file__).parent
ANSWER_FILL = PatternFill("solid", fgColor="FFF2CC")
HEADER_FILL = PatternFill("solid", fgColor="D9E1F2")
WRAP = Alignment(wrap_text=True, vertical="top")

# Sheet name, intro, choices (same as index.html), note prompt, columns (header, width).
SHEETS = {
    "endings": (
        "1 Endings",
        "Our system guesses that these documents ended, because the document they guide or "
        "amend ended. Until an expert confirms the rule, the site only flags them. For each one: "
        "did it stop applying by the date shown? (about 25 minutes)",
        ["Yes - ended by then", "No - still in force then", "Partly ended", "Not sure"],
        "If you know: which document ended it, and from when?",
        [
            ("ID", 8),
            ("Document", 18),
            ("Title", 50),
            ("Why we think it ended", 34),
            ("Ended by (our guess)", 14),
        ],
    ),
    "old": (
        "2 Old documents",
        "These old documents have no ending recorded anywhere in our sources, and they keep "
        "outranking current law in search. For each one: was it still in force on the case "
        "dates shown? "
        "(about 15 minutes)",
        ["Ended before these dates", "In force on these dates", "Partly in force", "Not sure"],
        "If ended: by which document, and from when?",
        [("ID", 8), ("Document", 18), ("Title", 50), ("Issued", 12), ("Case dates", 26)],
    ),
    "cases": (
        "3 Essential provisions",
        "Each case is a practitioner's question with the provisions we marked essential to answer "
        "it. Our search scores itself against these lists, so a wrong list makes a miss look real "
        "when it is not. Are these the provisions that decide the answer? (about 50 minutes)",
        ["The list is right", "Something is missing or wrong", "Not sure"],
        "What should be added or removed? A document and article is enough.",
        [
            ("Case", 7),
            ("Date", 11),
            ("Question", 40),
            ("Reference answer", 36),
            ("All provisions (E essential, S supporting)", 36),
            ("Text of the essential provisions", 70),
            ("Our question for you", 34),
        ],
    ),
    "answers": (
        "4 Graded answers",
        "These are the system's answers to 15 questions, with our reference answer. Please give "
        "your own grade. (about 45 minutes)",
        ["Correct", "Partly right", "Wrong", "Refused but should answer", "Refusal is right"],
        "Anything the answer gets wrong or misses?",
        [("Case", 7), ("Question", 40), ("Reference answer", 40), ("System's answer", 70)],
    ),
}


def _date(value: str) -> str:
    return date.fromisoformat(value).strftime("%d/%m/%Y")


def _rows(key: str, items: list[dict]) -> list[list[str]]:
    rule = {"guidance": "It guides", "amendment": "It amends"}
    if key == "endings":
        return [
            [
                i["id"],
                i["document"],
                i["title"],
                f"{rule[i['rule']]} {i['parent']}, which ended",
                _date(i["inferred_end"]),
            ]
            for i in items
        ]
    if key == "old":
        return [
            [
                i["id"],
                i["document"],
                i["title"],
                _date(i["issued"]),
                ", ".join(f"{c} {d}" for c, d in sorted(i["case_dates"].items())),
            ]
            for i in items
        ]
    if key == "cases":
        return [
            [
                i["case"],
                i["date"],
                i["question"],
                i["gold_answer"],
                i["gold_provisions"].replace(" | ", "\n"),
                "\n\n".join(f"{e['provision']}:\n{e['text']}" for e in i["essential"]),
                i["note"] or "",
            ]
            for i in items
        ]
    return [
        [
            i["case"],
            i["question"],
            i["gold_answer"],
            i["answer"] or "(The system refused: it found too little evidence to answer.)",
        ]
        for i in items
        if not i["excluded"]
    ]


def build(packet: dict, output: Path) -> None:
    book = Workbook()
    intro = book.active
    assert intro is not None
    intro.title = "Read me"
    lines = [
        "TaxLens expert review",
        "",
        "Four independent parts, one per sheet. Do any of them, in any order, and stop whenever "
        "you like.",
        "In each sheet, the yellow columns are yours: pick an answer from the list in "
        "'Your answer', and add a note if you wish. A short note helps most where you "
        "disagree with us.",
        "'Not sure' is always a good answer. Leave a row empty to skip it.",
        "When you are done, or part way, save the file and send it back by email.",
        "",
        "Legal texts are as held in our corpus; scanned documents may contain OCR errors.",
    ]
    for row, text in enumerate(lines, start=1):
        intro.cell(row, 1, text).alignment = Alignment(wrap_text=True)
    intro["A1"].font = Font(bold=True, size=14)
    intro.column_dimensions["A"].width = 110

    for key, (name, lead, choices, note, columns) in SHEETS.items():
        # Excel splits a list on commas, so no choice may hold one.
        assert not any("," in choice for choice in choices)
        sheet = book.create_sheet(name)
        sheet.cell(1, 1, lead).alignment = Alignment(wrap_text=True, vertical="top")
        width = len(columns) + 2
        sheet.merge_cells(start_row=1, start_column=1, end_row=1, end_column=width)
        sheet.row_dimensions[1].height = 48
        headers = [h for h, _ in columns] + ["Your answer", note]
        widths = [w for _, w in columns] + [26, 40]
        for col, (header, w) in enumerate(zip(headers, widths, strict=True), start=1):
            cell = sheet.cell(2, col, header)
            cell.font = Font(bold=True)
            cell.alignment = WRAP
            cell.fill = ANSWER_FILL if col > len(columns) else HEADER_FILL
            sheet.column_dimensions[cell.column_letter].width = w
        rows = _rows(key, packet[key])
        validation = DataValidation(
            type="list",
            formula1='"' + ",".join(choices) + '"',
            allow_blank=True,
            showErrorMessage=True,
            errorTitle="Pick from the list",
            error="Please choose one of the answers in the list, or leave it empty.",
        )
        sheet.add_data_validation(validation)
        for r, values in enumerate(rows, start=3):
            for col, value in enumerate(values, start=1):
                sheet.cell(r, col, ILLEGAL_CHARACTERS_RE.sub("", value)).alignment = WRAP
            for col in (len(columns) + 1, len(columns) + 2):
                sheet.cell(r, col).fill = ANSWER_FILL
                sheet.cell(r, col).alignment = WRAP
            validation.add(sheet.cell(r, len(columns) + 1))
        sheet.freeze_panes = "B3"
    output.parent.mkdir(parents=True, exist_ok=True)
    book.save(output)


def main() -> None:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("--output", type=Path, default=HERE / "TaxLens-expert-review.xlsx")
    arguments = parser.parse_args()
    build(json.loads((HERE / "packet.json").read_text(encoding="utf-8")), arguments.output)
    print(arguments.output)


if __name__ == "__main__":
    main()
