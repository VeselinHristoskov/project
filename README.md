# Flashcard CLI Study Program

A terminal-based flashcard application with **spaced repetition scheduling**, built entirely with the Python 3 standard library.

## Features

- **CRUD operations** — Create, read, update, and delete flashcards
- **Quiz mode** — Study due cards with self-grading and automatic SRS scheduling
- **Spaced repetition** — Simple, deterministic algorithm that spaces reviews over time
- **Statistics** — View overall accuracy, due counts, and hardest cards
- **Export** — Generate CSV or TXT reports of your flashcard data
- **Persistent storage** — Progress is saved to a JSON file across sessions
- **Schema migration** — Older data files are safely upgraded with missing field defaults

## How to Run

```bash
python main.py
```

To use a custom data file location:

```bash
python main.py --data path/to/my_cards.json
```

**Requirements:** Python 3.10+ (standard library only — no external packages needed).

## Data File

Flashcards are stored in `data/cards.json` by default. The file is created automatically if it doesn't exist.

### JSON Card Schema

Each flashcard is stored as a JSON object:

```json
{
  "id": "FC0001",
  "question": "What is a dictionary in Python?",
  "answer": "A mutable, unordered collection of key-value pairs.",
  "tags": ["python", "basics"],
  "created_at": "2026-03-04T12:34:56",
  "updated_at": "2026-03-04T12:34:56",
  "stats": {
    "attempts": 5,
    "correct": 4,
    "wrong": 1,
    "streak": 3
  },
  "srs": {
    "interval_days": 8,
    "due_date": "2026-03-12"
  }
}
```

- **id** — Auto-generated unique identifier (FC0001, FC0002, …)
- **tags** — Optional list; stored as `[]` if none provided
- **stats** — Tracks review history per card
- **srs** — Spaced repetition scheduling fields

## Menu Options

| # | Option | Description |
|---|--------|-------------|
| 1 | List flashcards | Compact table view with optional tag filtering |
| 2 | Add a new flashcard | Create a card with question, answer, and optional tags |
| 3 | Edit an existing flashcard | Modify question, answer, or tags by ID |
| 4 | Delete a flashcard | Remove a card by ID (with confirmation) |
| 5 | Quiz mode | Study all due/overdue cards with self-grading |
| 6 | View statistics | See totals, accuracy, and hardest cards |
| 7 | Export report | Save card data to CSV or TXT in the `exports/` folder |
| 8 | Save and exit | Persist changes and quit |

## Quiz Mode & SRS Rules

During a quiz session, only cards that are **due today or overdue** are presented. For each card:

1. The question is displayed
2. Press Enter to reveal the answer
3. Self-grade: did you get it right? (y/n)

### Spaced Repetition Algorithm

- **Correct answer:**
  - `streak += 1`
  - `interval_days = min(interval_days × 2, 60)`
  - `due_date = today + interval_days`

- **Incorrect answer:**
  - `streak = 0`
  - `interval_days = 1`
  - `due_date = today + 1`

This means correctly-answered cards are shown less frequently (1 → 2 → 4 → 8 → 16 → 32 → 60 day intervals), while missed cards reset to daily review.

## Export

Choose option 7 from the menu to export your flashcard data:

- **CSV** — Comma-separated file importable into spreadsheets
- **TXT** — Plain-text formatted report

Files are saved to the `exports/` directory (created automatically). You can specify a custom filename or use the default.

## Project Structure

```
flashcards/
  README.md
  main.py                  # Entry point — run this
  flashcards/
    __init__.py             # Package marker
    models.py               # Card creation, ID generation, schema migration
    storage.py              # JSON load/save with error handling
    quiz.py                 # Study session logic and SRS algorithm
    stats.py                # Statistics computation and display
    export.py               # CSV/TXT export
    ui.py                   # Menu, listing, and CRUD interaction flows
    utils.py                # Date helpers, text helpers, input prompts
  data/
    cards.json              # Default flashcard database (auto-created)
```
