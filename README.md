# software-factory-note-app

A simple command-line note-taking app, built feature by feature by the
[Ankabut software factory](https://github.com/raj3sh1/ankabut-software-factory) from GitHub issues.

```bash
python3 -m notes --version
python3 -m notes add "Title" "Body text"
python3 -m notes list
python3 -m notes show 1
python3 -m notes delete 1
```

Notes are stored in `$NOTES_FILE`, or `~/.notes.json` when it is not set.

## How this repository is built

Nobody writes features here by hand. Each feature is a GitHub issue; the factory turns it into a pull request.

1. **Issue.** A feature is a GitHub issue with a clear description and an `## Acceptance criteria` list.
   Issues waiting their turn carry the `backlog` label.
2. **Ready.** When QE has written the hidden end-to-end journey for the issue, the issue gets the
   `factory-ready` label. Only `factory-ready` issues appear in the Ankabut Tower.
3. **Tower.** The developer refreshes the Tower, picks the issue and dispatches it. The factory runs
   triage → spec → implement → checks → e2e → review → verify → pull request, and the developer answers
   any gate (clarification, approval) in the Tower.
4. **Pull request.** The factory opens a draft pull request linked to the issue. CI (`factory-ci`) runs the
   same build profile. A human reviews and merges it on GitHub; the factory never merges.

## Conventions for contributors and coding agents

- Python 3.11 or newer, **standard library only** (no third-party packages, no `pyproject` dependencies).
- Source in `src/notes/`, unit tests in `tests/` with `unittest`. Tests put `src` on `sys.path` the same way
  `tests/test_version.py` does.
- Build profile (what CI and the factory run):
  - `python3 -m unittest discover -s tests -t .`
  - `python3 -m compileall -q src`
- Command-line errors print a one-line message to stderr and exit non-zero; never a traceback.
- Notes are stored in one JSON file: `$NOTES_FILE`, or `~/.notes.json` when it is not set.
- One issue per pull request; keep changes small and add tests that fail without the change.

## Roadmap

| # | Feature | Status |
|---|---|---|
| 1 | Note storage (`notes.store.NoteStore`) | done |
| 2 | Command line: `add`, `list`, `show`, `delete` | done |
| 3 | Edit notes | planned |
| 4 | Search notes | planned |
| 5 | Tag notes | planned |
