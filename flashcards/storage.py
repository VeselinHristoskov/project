"""
storage.py — JSON file I/O for flashcard data.

Handles loading, saving, and ensuring the data file exists.
Includes robust error handling for missing or corrupt files.
"""

import json
import os
import shutil
from datetime import datetime
from flashcards.models import migrate_card


# ---------------------------------------------------------------------------
# File helpers
# ---------------------------------------------------------------------------

def ensure_data_file(path: str) -> None:
    """Create the data file (and parent directories) if they don't exist.

    An empty JSON list is written as the initial content.
    """
    directory = os.path.dirname(path)
    if directory and not os.path.isdir(directory):
        os.makedirs(directory, exist_ok=True)
    if not os.path.isfile(path):
        with open(path, "w", encoding="utf-8") as fh:
            json.dump([], fh)


# ---------------------------------------------------------------------------
# Load
# ---------------------------------------------------------------------------

def load_cards(path: str) -> list[dict]:
    """Load flashcards from a JSON file at *path*.

    Behaviour:
      - If the file does not exist, create it with an empty list and return [].
      - If the JSON is invalid, prompt the user to either:
            (a) start with an empty list (safe mode), or
            (b) back up the corrupt file and start fresh.
      - On successful load, migrate every card so missing fields get defaults.

    Returns:
        A list of flashcard dicts.
    """
    ensure_data_file(path)

    try:
        with open(path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
    except json.JSONDecodeError as exc:
        print(f"\n  Warning: '{path}' contains invalid JSON.")
        print(f"  Error detail: {exc}")
        data = _handle_corrupt_file(path)
    except OSError as exc:
        print(f"\n  Error reading '{path}': {exc}")
        print("  Starting with an empty card list.")
        data = []

    if not isinstance(data, list):
        print(f"\n  Warning: expected a JSON list in '{path}', "
              f"but found {type(data).__name__}.")
        print("  Starting with an empty card list.")
        data = []

    # Migrate each card to ensure schema completeness
    for card in data:
        migrate_card(card)

    return data


def _handle_corrupt_file(path: str) -> list:
    """Give the user options when the JSON file is corrupt.

    Returns an empty list regardless of the user's choice.
    """
    print("\n  How would you like to proceed?")
    print("    1) Load an empty list (safe mode)")
    print("    2) Back up the broken file and start fresh")

    while True:
        choice = input("  Enter 1 or 2: ").strip()
        if choice == "1":
            print("  Continuing with an empty card list.")
            return []
        if choice == "2":
            backup = path + f".bak.{datetime.now():%Y%m%d%H%M%S}"
            try:
                shutil.copy2(path, backup)
                print(f"  Backup saved to '{backup}'.")
            except OSError as exc:
                print(f"  Could not create backup: {exc}")
            # Overwrite with empty list
            try:
                with open(path, "w", encoding="utf-8") as fh:
                    json.dump([], fh)
            except OSError:
                pass
            print("  Starting fresh with an empty card list.")
            return []
        print("  Please enter 1 or 2.")


# ---------------------------------------------------------------------------
# Save
# ---------------------------------------------------------------------------

def save_cards(path: str, cards: list[dict]) -> None:
    """Write the list of flashcard dicts to *path* as pretty-printed JSON.

    Creates parent directories if they don't exist.

    Raises:
        OSError: If the file cannot be written (propagated to caller).
    """
    directory = os.path.dirname(path)
    if directory and not os.path.isdir(directory):
        os.makedirs(directory, exist_ok=True)

    with open(path, "w", encoding="utf-8") as fh:
        json.dump(cards, fh, indent=2, ensure_ascii=False)
