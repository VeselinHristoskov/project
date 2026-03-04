"""
quiz.py — Quiz (study session) logic with spaced repetition scheduling.

Implements the study loop and the simple SRS algorithm:
  - Correct answer: streak += 1, interval *= 2 (max 60), due = today + interval
  - Wrong answer:   streak = 0, interval = 1,          due = today + 1
"""

from datetime import date
from flashcards.utils import (
    today_iso, now_iso, parse_iso_date, add_days,
    prompt_yes_no, truncate,
)


# ---------------------------------------------------------------------------
# Due-card filtering
# ---------------------------------------------------------------------------

def get_due_cards(cards: list[dict], ref_date: date | None = None) -> list[dict]:
    """Return cards whose due_date is today or earlier (overdue).

    Args:
        cards:    Full list of flashcard dicts.
        ref_date: Reference date (defaults to today).

    Returns:
        A list of due card dicts (references to the originals).
    """
    if ref_date is None:
        ref_date = date.today()

    due = []
    for card in cards:
        try:
            due_date = parse_iso_date(card["srs"]["due_date"])
        except (KeyError, ValueError):
            # If due_date is missing or unparseable, treat as due now
            due.append(card)
            continue
        if due_date <= ref_date:
            due.append(card)
    return due


# ---------------------------------------------------------------------------
# SRS update
# ---------------------------------------------------------------------------

def update_srs(card: dict, correct: bool) -> None:
    """Apply the spaced repetition algorithm to *card* after a review.

    Modifies the card **in place**.

    Args:
        card:    The flashcard dict being reviewed.
        correct: True if the user self-graded as correct.
    """
    stats = card["stats"]
    srs = card["srs"]

    stats["attempts"] += 1

    if correct:
        stats["correct"] += 1
        stats["streak"] += 1
        srs["interval_days"] = min(srs["interval_days"] * 2, 60)
    else:
        stats["wrong"] += 1
        stats["streak"] = 0
        srs["interval_days"] = 1

    new_due = add_days(date.today(), srs["interval_days"])
    srs["due_date"] = new_due.isoformat()
    card["updated_at"] = now_iso()


# ---------------------------------------------------------------------------
# Study session
# ---------------------------------------------------------------------------

def run_quiz(cards: list[dict]) -> dict:
    """Run an interactive study session on all due cards.

    Returns a summary dict:
        {
            "reviewed": int,
            "correct": int,
            "wrong": int,
            "accuracy": float,   # 0.0 – 100.0
        }

    If no cards are due, prints a message and returns a summary with zeros.
    """
    due = get_due_cards(cards)
    if not due:
        print("\n  No cards are due for review today. Great job staying on top!")
        return {"reviewed": 0, "correct": 0, "wrong": 0, "accuracy": 0.0}

    print(f"\n  Starting quiz — {len(due)} card(s) due.\n")

    correct_count = 0
    wrong_count = 0

    for i, card in enumerate(due, start=1):
        print(f"  --- Card {i}/{len(due)} [{card['id']}] ---")
        print(f"  Q: {card['question']}")
        input("  (Press Enter to reveal the answer...)")
        print(f"  A: {card['answer']}\n")

        got_it = prompt_yes_no("  Did you get it right? (y/n): ")
        update_srs(card, correct=got_it)

        if got_it:
            correct_count += 1
            print("  Correct! Well done.\n")
        else:
            wrong_count += 1
            print("  Incorrect. You'll see this one again soon.\n")

    reviewed = correct_count + wrong_count
    accuracy = (correct_count / reviewed * 100) if reviewed else 0.0

    summary = {
        "reviewed": reviewed,
        "correct": correct_count,
        "wrong": wrong_count,
        "accuracy": accuracy,
    }

    _print_summary(summary)
    return summary


def _print_summary(summary: dict) -> None:
    """Display the end-of-session summary."""
    print("  ============================")
    print("       Session Summary")
    print("  ============================")
    print(f"  Cards reviewed : {summary['reviewed']}")
    print(f"  Correct        : {summary['correct']}")
    print(f"  Wrong          : {summary['wrong']}")
    print(f"  Accuracy       : {summary['accuracy']:.1f}%")
    print("  ============================\n")
