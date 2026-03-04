"""
ui.py — Terminal UI rendering helpers.

Provides the main menu, card listing (with optional tag filter),
and all CRUD interaction flows.
"""

from flashcards.models import make_card, next_card_id, find_card_by_id
from flashcards.utils import (
    truncate, prompt_nonempty, prompt_yes_no,
    prompt_int_range, parse_tags, now_iso,
)


# ---------------------------------------------------------------------------
# Main menu
# ---------------------------------------------------------------------------

MENU = """\
  ===================================
      Flashcard Study Program
  ===================================
  1. List flashcards
  2. Add a new flashcard
  3. Edit an existing flashcard
  4. Delete a flashcard
  5. Quiz mode (study session)
  6. View statistics
  7. Export report
  8. Save and exit
  ==================================="""


def show_menu() -> int:
    """Display the main menu and return the user's choice (1–8)."""
    print(MENU)
    return prompt_int_range("  Enter your choice (1-8): ", 1, 8)


# ---------------------------------------------------------------------------
# 1. List flashcards
# ---------------------------------------------------------------------------

def list_cards(cards: list[dict]) -> None:
    """Display a compact table of all flashcards.

    Optionally filter by tag (prompted).
    """
    if not cards:
        print("\n  No flashcards found.\n")
        return

    # Optional tag filter
    tag_filter = input(
        "  Filter by tag (leave blank for all): "
    ).strip().lower()

    filtered = cards
    if tag_filter:
        filtered = [
            c for c in cards
            if tag_filter in [t.lower() for t in c.get("tags", [])]
        ]
        if not filtered:
            print(f"\n  No cards found with tag '{tag_filter}'.\n")
            return

    print()
    header = f"  {'ID':<8} {'Due':<12} {'Tags':<20} {'Question'}"
    print(header)
    print(f"  {'-'*8} {'-'*12} {'-'*20} {'-'*40}")
    for card in filtered:
        cid = card.get("id", "?")
        due = card.get("srs", {}).get("due_date", "?")
        tags = ", ".join(card.get("tags", [])) or "-"
        question = truncate(card.get("question", ""), 40)
        print(f"  {cid:<8} {due:<12} {truncate(tags, 20):<20} {question}")
    print(f"\n  ({len(filtered)} card(s) shown)\n")


# ---------------------------------------------------------------------------
# 2. Add a flashcard
# ---------------------------------------------------------------------------

def add_card(cards: list[dict]) -> dict:
    """Interactively add a new flashcard.

    Returns:
        The newly created card dict (already appended to *cards*).
    """
    print("\n  --- Add New Flashcard ---")
    question = prompt_nonempty("  Question: ")
    answer = prompt_nonempty("  Answer: ")
    raw_tags = input("  Tags (comma-separated, optional): ").strip()
    tags = parse_tags(raw_tags)

    card_id = next_card_id(cards)
    card = make_card(card_id, question, answer, tags)
    cards.append(card)

    print(f"\n  Flashcard {card_id} added successfully!\n")
    return card


# ---------------------------------------------------------------------------
# 3. Edit a flashcard
# ---------------------------------------------------------------------------

def edit_card(cards: list[dict]) -> None:
    """Interactively edit an existing flashcard by ID.

    Fields left blank (just pressing Enter) retain their current value.
    """
    print("\n  --- Edit Flashcard ---")
    card_id = input("  Enter card ID (e.g. FC0001): ").strip().upper()
    card = find_card_by_id(cards, card_id)

    if card is None:
        print(f"  Card '{card_id}' not found.\n")
        return

    print(f"  Current question: {card['question']}")
    new_q = input("  New question (Enter to keep): ").strip()
    if new_q:
        card["question"] = new_q

    print(f"  Current answer: {card['answer']}")
    new_a = input("  New answer (Enter to keep): ").strip()
    if new_a:
        card["answer"] = new_a

    print(f"  Current tags: {', '.join(card['tags']) or '(none)'}")
    new_tags = input("  New tags (Enter to keep): ").strip()
    if new_tags:
        card["tags"] = parse_tags(new_tags)

    card["updated_at"] = now_iso()
    print(f"  Flashcard {card_id} updated.\n")


# ---------------------------------------------------------------------------
# 4. Delete a flashcard
# ---------------------------------------------------------------------------

def delete_card(cards: list[dict]) -> None:
    """Interactively delete a flashcard by ID (with confirmation)."""
    print("\n  --- Delete Flashcard ---")
    card_id = input("  Enter card ID (e.g. FC0001): ").strip().upper()
    card = find_card_by_id(cards, card_id)

    if card is None:
        print(f"  Card '{card_id}' not found.\n")
        return

    print(f"  Question: {card['question']}")
    if prompt_yes_no(f"  Are you sure you want to delete {card_id}? (y/n): "):
        cards.remove(card)
        print(f"  Flashcard {card_id} deleted.\n")
    else:
        print("  Deletion cancelled.\n")


# ---------------------------------------------------------------------------
# 7. Export prompt
# ---------------------------------------------------------------------------

def prompt_export() -> tuple[str, str]:
    """Prompt the user for export format and filename.

    Returns:
        (format, filename) — format is 'csv' or 'txt'.
    """
    print("\n  --- Export Report ---")
    print("  1. CSV")
    print("  2. TXT")
    choice = prompt_int_range("  Choose format (1-2): ", 1, 2)
    fmt = "csv" if choice == 1 else "txt"

    filename = input(
        f"  Filename (default: flashcards_report.{fmt}): "
    ).strip()
    if not filename:
        filename = f"flashcards_report.{fmt}"

    return fmt, filename
