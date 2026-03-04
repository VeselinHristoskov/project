#!/usr/bin/env python3
"""
main.py — Entry point for the Flashcard CLI Study Program.

Usage:
    python main.py [--data path/to/cards.json]
"""

import argparse
import sys

from flashcards.storage import load_cards, save_cards
from flashcards.ui import show_menu, list_cards, add_card, edit_card, delete_card, prompt_export
from flashcards.quiz import run_quiz
from flashcards.stats import display_stats
from flashcards.export import export_cards

DEFAULT_DATA_PATH = "data/cards.json"


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Flashcard CLI Study Program with spaced repetition."
    )
    parser.add_argument(
        "--data",
        default=DEFAULT_DATA_PATH,
        help=f"Path to the JSON data file (default: {DEFAULT_DATA_PATH})",
    )
    return parser.parse_args()


def main() -> None:
    """Run the main menu loop."""
    args = parse_args()
    data_path: str = args.data

    print("\n  Loading flashcards...")
    cards = load_cards(data_path)
    print(f"  Loaded {len(cards)} card(s) from '{data_path}'.\n")

    while True:
        try:
            choice = show_menu()
        except (EOFError, KeyboardInterrupt):
            # Ctrl-D or Ctrl-C at the menu → treat as "save and exit"
            print("\n")
            choice = 8

        try:
            if choice == 1:
                list_cards(cards)

            elif choice == 2:
                add_card(cards)
                save_cards(data_path, cards)

            elif choice == 3:
                edit_card(cards)
                save_cards(data_path, cards)

            elif choice == 4:
                delete_card(cards)
                save_cards(data_path, cards)

            elif choice == 5:
                run_quiz(cards)
                save_cards(data_path, cards)

            elif choice == 6:
                display_stats(cards)

            elif choice == 7:
                fmt, filename = prompt_export()
                path = export_cards(cards, fmt=fmt, filename=filename)
                print(f"\n  Report exported to '{path}'.\n")

            elif choice == 8:
                save_cards(data_path, cards)
                print("  All changes saved. Goodbye!\n")
                break

        except (EOFError, KeyboardInterrupt):
            print("\n  Operation cancelled. Returning to menu.\n")
        except Exception as exc:
            print(f"\n  An unexpected error occurred: {exc}")
            print("  Returning to menu.\n")


if __name__ == "__main__":
    main()
