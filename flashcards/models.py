"""
models.py — Flashcard data model helpers.

Provides functions to create, validate, and migrate flashcard dictionaries
that conform to the application's JSON schema.
"""

from datetime import datetime, date
from flashcards.utils import today_iso, now_iso


# ---------------------------------------------------------------------------
# Card creation
# ---------------------------------------------------------------------------

def make_card(card_id: str, question: str, answer: str,
              tags: list[str] | None = None) -> dict:
    """Create a new flashcard dictionary with default stats and SRS fields.

    Args:
        card_id:  Unique identifier, e.g. "FC0001".
        question: The question text.
        answer:   The answer text.
        tags:     Optional list of tag strings.

    Returns:
        A fully-initialized flashcard dict ready for storage.
    """
    now = now_iso()
    return {
        "id": card_id,
        "question": question,
        "answer": answer,
        "tags": tags if tags is not None else [],
        "created_at": now,
        "updated_at": now,
        "stats": {
            "attempts": 0,
            "correct": 0,
            "wrong": 0,
            "streak": 0,
        },
        "srs": {
            "interval_days": 1,
            "due_date": today_iso(),
        },
    }


# ---------------------------------------------------------------------------
# ID generation
# ---------------------------------------------------------------------------

def next_card_id(cards: list[dict]) -> str:
    """Generate the next unique card ID based on the existing cards list.

    Scans all current IDs of the form 'FCnnnn' and returns the next one.
    If the list is empty, returns 'FC0001'.
    """
    max_num = 0
    for card in cards:
        cid = card.get("id", "")
        if cid.startswith("FC") and cid[2:].isdigit():
            num = int(cid[2:])
            if num > max_num:
                max_num = num
    return f"FC{max_num + 1:04d}"


# ---------------------------------------------------------------------------
# Schema migration (backwards-compatible loading)
# ---------------------------------------------------------------------------

_DEFAULT_STATS = {
    "attempts": 0,
    "correct": 0,
    "wrong": 0,
    "streak": 0,
}

_DEFAULT_SRS = {
    "interval_days": 1,
    "due_date": today_iso(),
}


def migrate_card(card: dict) -> dict:
    """Ensure *card* has every required field; fill missing ones with defaults.

    This allows older JSON files (missing newer fields) to load safely.
    The card is modified **in place** and also returned for convenience.
    """
    card.setdefault("id", "FC0000")
    card.setdefault("question", "")
    card.setdefault("answer", "")
    card.setdefault("tags", [])
    card.setdefault("created_at", now_iso())
    card.setdefault("updated_at", now_iso())

    # stats sub-dict
    if "stats" not in card or not isinstance(card["stats"], dict):
        card["stats"] = dict(_DEFAULT_STATS)
    else:
        for key, default in _DEFAULT_STATS.items():
            card["stats"].setdefault(key, default)

    # srs sub-dict
    if "srs" not in card or not isinstance(card["srs"], dict):
        card["srs"] = dict(_DEFAULT_SRS)
    else:
        for key, default in _DEFAULT_SRS.items():
            card["srs"].setdefault(key, default)

    return card


def find_card_by_id(cards: list[dict], card_id: str) -> dict | None:
    """Return the card with the given *card_id*, or None if not found."""
    for card in cards:
        if card.get("id") == card_id:
            return card
    return None
