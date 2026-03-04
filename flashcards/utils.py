"""
utils.py — Small, reusable utility functions.

Contains date helpers, text helpers, and input-validation prompts used
throughout the application.
"""

from datetime import date, datetime, timedelta


# ---------------------------------------------------------------------------
# Date / time helpers
# ---------------------------------------------------------------------------

def today_iso() -> str:
    """Return today's date as an ISO string (YYYY-MM-DD)."""
    return date.today().isoformat()


def now_iso() -> str:
    """Return the current datetime as an ISO string (without microseconds)."""
    return datetime.now().replace(microsecond=0).isoformat()


def parse_iso_date(date_str: str) -> date:
    """Parse an ISO-formatted date string (YYYY-MM-DD) into a date object.

    Raises:
        ValueError: If the string cannot be parsed.
    """
    return date.fromisoformat(date_str)


def add_days(base: date, days: int) -> date:
    """Return *base* + *days* as a date object."""
    return base + timedelta(days=days)


# ---------------------------------------------------------------------------
# Text helpers
# ---------------------------------------------------------------------------

def truncate(text: str, max_len: int = 40) -> str:
    """Truncate *text* to *max_len* characters, adding '...' if shortened."""
    if len(text) <= max_len:
        return text
    return text[: max_len - 3] + "..."


# ---------------------------------------------------------------------------
# Input-validation prompts
# ---------------------------------------------------------------------------

def prompt_nonempty(prompt_text: str) -> str:
    """Repeatedly prompt the user until a non-empty string is entered.

    Args:
        prompt_text: The message shown to the user.

    Returns:
        A stripped, non-empty string.
    """
    while True:
        value = input(prompt_text).strip()
        if value:
            return value
        print("  Input cannot be empty. Please try again.")


def prompt_yes_no(prompt_text: str) -> bool:
    """Prompt the user for a yes/no answer. Returns True for 'y', False for 'n'.

    Re-prompts on any other input.
    """
    while True:
        value = input(prompt_text).strip().lower()
        if value in ("y", "yes"):
            return True
        if value in ("n", "no"):
            return False
        print("  Please enter 'y' or 'n'.")


def prompt_int_range(prompt_text: str, low: int, high: int) -> int:
    """Prompt for an integer in the range [low, high] (inclusive).

    Re-prompts on invalid or out-of-range input.
    """
    while True:
        raw = input(prompt_text).strip()
        try:
            value = int(raw)
        except ValueError:
            print(f"  Please enter a number between {low} and {high}.")
            continue
        if low <= value <= high:
            return value
        print(f"  Please enter a number between {low} and {high}.")


def parse_tags(raw: str) -> list[str]:
    """Split a comma-separated string into a cleaned list of tag strings.

    Empty or whitespace-only tags are discarded.

    >>> parse_tags("python, basics, ,  loops ")
    ['python', 'basics', 'loops']
    """
    return [t.strip() for t in raw.split(",") if t.strip()]
