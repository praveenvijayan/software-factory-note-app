"""Note storage backed by a single JSON file."""

from __future__ import annotations

import dataclasses
import json
from datetime import datetime, timezone
from typing import Any


@dataclasses.dataclass
class Note:
    id: int
    title: str
    body: str
    created_at: str


class NoteStore:
    def __init__(self, path: str):
        self._path = path
        self._notes: list[Note] = []
        self._next_id = 1
        self._load()

    def _load(self) -> None:
        try:
            with open(self._path, "r", encoding="utf-8") as fh:
                raw = fh.read()
        except FileNotFoundError:
            return

        if not raw.strip():
            return

        data: Any = json.loads(raw)
        if isinstance(data, dict):
            self._next_id = data.get("next_id", 1)
            self._notes = [Note(**item) for item in data.get("notes", [])]
        elif isinstance(data, list):
            self._notes = [Note(**item) for item in data]
            self._next_id = max((note.id for note in self._notes), default=0) + 1

    def _save(self) -> None:
        payload = {
            "next_id": self._next_id,
            "notes": [dataclasses.asdict(note) for note in self._notes],
        }
        with open(self._path, "w", encoding="utf-8") as fh:
            json.dump(payload, fh, indent=2)

    def add(self, title: str, body: str = "") -> int:
        if not title.strip():
            raise ValueError("title must not be empty or whitespace only")

        note = Note(
            id=self._next_id,
            title=title,
            body=body,
            created_at=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        )
        self._notes.append(note)
        self._next_id += 1
        self._save()
        return note.id

    def list(self) -> list[Note]:
        return self._notes.copy()

    def get(self, id: int) -> Note:
        for note in self._notes:
            if note.id == id:
                return note
        raise KeyError(id)

    def delete(self, id: int) -> None:
        for index, note in enumerate(self._notes):
            if note.id == id:
                del self._notes[index]
                self._save()
                return
        raise KeyError(id)
