"""Command-line entry point: `python -m notes`."""

from __future__ import annotations

import argparse
import os
import sys

from . import __version__
from .store import NoteStore


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="notes", description="A simple command-line note-taking app.")
    parser.add_argument("--version", action="version", version=f"notes {__version__}")

    subparsers = parser.add_subparsers(dest="command", metavar="COMMAND")

    add_parser = subparsers.add_parser("add", help="Add a note")
    add_parser.add_argument("title", help="Note title")
    add_parser.add_argument("body", nargs="?", default="", help="Note body")

    subparsers.add_parser("list", help="List notes")

    show_parser = subparsers.add_parser("show", help="Show a note")
    show_parser.add_argument("id", type=int, help="Note ID")

    delete_parser = subparsers.add_parser("delete", help="Delete a note")
    delete_parser.add_argument("id", type=int, help="Note ID")

    return parser


def _store_path() -> str:
    return os.environ.get("NOTES_FILE") or os.path.expanduser("~/.notes.json")


def _run_command(args: argparse.Namespace) -> int:
    store = NoteStore(_store_path())

    if args.command == "add":
        note_id = store.add(args.title, args.body)
        print(f"Added note {note_id}")
        return 0

    if args.command == "list":
        notes = store.list()
        if not notes:
            print("No notes.")
        else:
            for note in notes:
                print(f"{note.id}\t{note.title}")
        return 0

    if args.command == "show":
        try:
            note = store.get(args.id)
        except KeyError:
            print(f"Note {args.id} not found", file=sys.stderr)
            return 1
        print(note.title)
        print()
        print(note.body)
        return 0

    if args.command == "delete":
        try:
            store.delete(args.id)
        except KeyError:
            print(f"Note {args.id} not found", file=sys.stderr)
            return 1
        print(f"Deleted note {args.id}")
        return 0

    return 2


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command is None:
        parser.print_help()
        return 0

    try:
        return _run_command(args)
    except Exception as exc:
        message = str(exc).replace("\n", " ").replace("\r", " ")
        print(f"error: {message}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
