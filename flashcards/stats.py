"""
stats.py — Statistics computation and display.

Calculates aggregate statistics across all flashcards and identifies
the hardest cards by wrong-answer count.
"""

from datetime import date
from flashcards.utils import parse_iso_date, truncate


def compute_stats(cards: list[dict]) -> dict:
    """Compute aggregate statistics for all cards.

    Returns a dict with:
        total_cards:    int
        due_today:      int   (cards with due_date <= today)
        total_attempts: int
        total_correct:  int
        total_wrong:    int
        accuracy:       float (0.0 – 100.0)
    """
    today = date.today()
    total_attempts = 0
    total_correct = 0
    total_wrong = 0
    due_today = 0

    for card in cards:
        s = card.get("stats", {})
        total_attempts += s.get("attempts", 0)
        total_correct += s.get("correct", 0)
        total_wrong += s.get("wrong", 0)

        try:
            due = parse_iso_date(card["srs"]["due_date"])
            if due <= today:
                due_today += 1
        except (KeyError, ValueError):
            due_today += 1  # unparseable → treat as due

    accuracy = (total_correct / total_attempts * 100) if total_attempts else 0.0

    return {
        "total_cards": len(cards),
        "due_today": due_today,
        "total_attempts": total_attempts,
        "total_correct": total_correct,
        "total_wrong": total_wrong,
        "accuracy": accuracy,
    }


def get_hardest_cards(cards: list[dict], top_n: int = 5) -> list[dict]:
    """Return the *top_n* cards with the highest wrong-answer count.

    Only cards with at least one wrong answer are considered.
    Returns a list of dicts: {id, wrong, question}.
    """
    ranked = []
    for card in cards:
        wrong = card.get("stats", {}).get("wrong", 0)
        if wrong > 0:
            ranked.append({
                "id": card["id"],
                "wrong": wrong,
                "question": card["question"],
            })
    ranked.sort(key=lambda c: c["wrong"], reverse=True)
    return ranked[:top_n]


def display_stats(cards: list[dict]) -> None:
    """Print a formatted statistics summary to the terminal."""
    if not cards:
        print("\n  No flashcards in the database yet.\n")
        return

    st = compute_stats(cards)

    print("\n  ==============================")
    print("        Flashcard Statistics")
    print("  ==============================")
    print(f"  Total cards      : {st['total_cards']}")
    print(f"  Due today        : {st['due_today']}")
    print(f"  Total attempts   : {st['total_attempts']}")
    print(f"  Total correct    : {st['total_correct']}")
    print(f"  Total wrong      : {st['total_wrong']}")
    print(f"  Overall accuracy : {st['accuracy']:.1f}%")
    print("  ==============================\n")

    hardest = get_hardest_cards(cards)
    if hardest:
        print("  Hardest Cards (most wrong answers):")
        print(f"  {'ID':<8} {'Wrong':>5}  Question")
        print(f"  {'-'*8} {'-'*5}  {'-'*40}")
        for h in hardest:
            print(f"  {h['id']:<8} {h['wrong']:>5}  {truncate(h['question'], 40)}")
        print()
