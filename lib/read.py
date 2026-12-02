from __future__ import annotations

import shutil
from pathlib import Path

from .ui import clear_screen, print_line, read_key, select_menu

ROOT = Path(__file__).resolve().parent.parent
READING_DIR = ROOT / "reading"
CAMBRIDGE_BOOKS = [str(n) for n in range(15, 21)]
PARTS = ("part1", "part2", "part3")


def passage_path(book: str, part: str) -> Path:
    return READING_DIR / book / f"{part}.md"


def _viewport_height() -> int:
    size = shutil.get_terminal_size(fallback=(80, 24))
    # Reserve header + footer lines.
    return max(5, size.lines - 6)


def view_passage(book: str, part: str) -> None:
    path = passage_path(book, part)
    if not path.exists():
        clear_screen()
        print_line(f"=== READ / Cambridge {book} / {part} ===")
        print_line()
        print_line(f"Missing file: {path.relative_to(ROOT)}")
        print_line()
        print_line("q quit")
        while True:
            key = read_key()
            if key["type"] in {"ctrl_c", "esc"}:
                return
            if key["type"] == "char" and key["value"].lower() == "q":
                return

    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines:
        lines = ["(empty passage)"]

    offset = 0
    while True:
        height = _viewport_height()
        max_offset = max(0, len(lines) - height)
        offset = max(0, min(offset, max_offset))
        visible = lines[offset : offset + height]

        clear_screen()
        print_line(f"=== READ / Cambridge {book} / {part} ===")
        print_line(f"lines {offset + 1}-{offset + len(visible)} / {len(lines)}")
        print_line()
        for line in visible:
            print_line(line)
        print_line()
        print_line("↑/↓ scroll  q quit")

        key = read_key()
        if key["type"] in {"ctrl_c", "esc"}:
            return
        if key["type"] == "up":
            offset = max(0, offset - 1)
            continue
        if key["type"] == "down":
            offset = min(max_offset, offset + 1)
            continue
        if key["type"] == "char" and key["value"].lower() == "q":
            return


def select_part(book: str) -> None:
    options = [(part, part) for part in PARTS] + [("__quit__", "quit")]
    while True:
        choice = select_menu(
            f"=== READ / Cambridge {book} ===",
            options,
            sep_before={"__quit__"},
        )
        if choice is None or choice == "__quit__":
            return
        view_passage(book, choice)


def read_mode() -> None:
    options = [(book, book) for book in CAMBRIDGE_BOOKS] + [("__quit__", "quit")]
    while True:
        choice = select_menu(
            "=== READ / select Cambridge ===",
            options,
            sep_before={"__quit__"},
        )
        if choice is None or choice == "__quit__":
            return
        select_part(choice)
