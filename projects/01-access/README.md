# Admin Access Review

Offline evidence-review workspace for fictional sign-in and admin activity records.

## Launch on Windows

Requires **Python 3.10 or newer** (no extra packages needed).

1. Open this folder (`01-access`) in File Explorer, click the address bar, type `cmd` (or `powershell`), and press **Enter**.
2. Run:
   ```bat
   py app.py
   ```
   (Or `python app.py` on Windows; `python3 app.py` on macOS/Linux.)
3. Open the exact `http://127.0.0.1:...` address printed in the terminal.
4. Keep the terminal open while working. Press `Ctrl+C` to stop. Restart after editing Python files.

## Workspace overview

- **Practice dataset** (`quick.json`): loads on startup with workspace `North` selected.
- **Full sample** (`sample.json`): multi-record dataset including session history.
- **Open JSON**: load any custom JSON input file under 2 MB.
- **Reference rules** (`/guide`): complete expected behavior rules.
- **Edit JSON & compare runs**: expandable panel for testing minimal inputs, saving checkpoints, and copying output JSON.

See **REWIND Participant Guide.docx** for the problem statement, narrated walkthrough, repair goals, and submission checklist.

## Judging interface

`engine.run(batch)` returns `rows`, `cards`, and `export`. All records are synthetic and offline — there is no login service, password entry, or live system access.
