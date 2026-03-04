"""
export.py — Export flashcard data to CSV or TXT files.

Creates an ``exports/`` directory if it doesn't exist and writes
a report containing card data, stats, and SRS info.
"""

import csv
import os
from flashcards.utils import truncate


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def export_cards(cards: list[dict], fmt: str = "csv",
                 filename: str | None = None) -> str:
    """Export flashcard data to a file.

    Args:
        cards:    List of flashcard dicts.
        fmt:      'csv' or 'txt'.
        filename: Output filename (placed in the exports/ directory).
                  A default is generated if not provided.

    Returns:
        The full path of the written file.
    """
    export_dir = "exports"
    os.makedirs(export_dir, exist_ok=True)

    if filename is None:
        filename = f"flashcards_report.{fmt}"

    # Ensure extension matches format
    if not filename.endswith(f".{fmt}"):
        filename += f".{fmt}"

    path = os.path.join(export_dir, filename)

    if fmt == "csv":
        _write_csv(path, cards)
    else:
        _write_txt(path, cards)

    return path


# ---------------------------------------------------------------------------
# CSV export
# ---------------------------------------------------------------------------

_CSV_HEADERS = [
    "ID", "Due Date", "Tags", "Attempts", "Correct", "Wrong",
    "Accuracy %", "Question", "Answer",
]


def _write_csv(path: str, cards: list[dict]) -> None:
    """Write cards to a CSV file at *path*."""
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(_CSV_HEADERS)
        for card in cards:
            writer.writerow(_card_row(card))


# ---------------------------------------------------------------------------
# TXT export
# ---------------------------------------------------------------------------

def _write_txt(path: str, cards: list[dict]) -> None:
    """Write cards to a plain-text report file at *path*."""
    col_widths = [8, 12, 20, 9, 8, 6, 10, 42, 42]
    headers = _CSV_HEADERS

    with open(path, "w", encoding="utf-8") as fh:
        fh.write("Flashcard Report\n")
        fh.write("=" * 80 + "\n\n")

        # Header row
        header_line = "  ".join(
            h.ljust(w) for h, w in zip(headers, col_widths)
        )
        fh.write(header_line + "\n")
        fh.write("-" * len(header_line) + "\n")

        # Data rows
        for card in cards:
            row = _card_row(card)
            line = "  ".join(
                str(v).ljust(w) for v, w in zip(row, col_widths)
            )
            fh.write(line + "\n")

        fh.write(f"\nTotal cards: {len(cards)}\n")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _card_row(card: dict) -> list:
    """Convert a card dict into a flat row of values for export."""
    stats = card.get("stats", {})
    attempts = stats.get("attempts", 0)
    correct = stats.get("correct", 0)
    wrong = stats.get("wrong", 0)
    accuracy = f"{correct / attempts * 100:.1f}" if attempts else "N/A"

    return [
        card.get("id", ""),
        card.get("srs", {}).get("due_date", ""),
        ", ".join(card.get("tags", [])),
        attempts,
        correct,
        wrong,
        accuracy,
        card.get("question", ""),
        card.get("answer", ""),
    ]
