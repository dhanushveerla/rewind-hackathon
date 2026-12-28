# StockCast

Offline demand-forecasting and purchase-order workspace using sample store sales.

## Launch on Windows

Requires **Python 3.10 or newer** (no extra packages needed).

1. Open this folder (`02-forecast`) in File Explorer, click the address bar, type `cmd` (or `powershell`), and press **Enter**.
2. Run:
   ```bat
   py app.py
   ```
   (Or `python app.py` on Windows; `python3 app.py` on macOS/Linux.)
3. Open the exact `http://127.0.0.1:...` address printed in the terminal.
4. Keep the terminal open while working. Press `Ctrl+C` to stop. Restart after editing Python files.

## Workspace overview

- **Practice dataset** (`quick.json`): loads on startup with store `East` selected.
- **Full sample** (`sample.json`): multi-day sales history including revisions, out-of-window rows, and cross-store SKUs.
- **Budget controls**: expandable panel to adjust the integer-cent spending limit.
- **Open JSON**: load any custom JSON input file under 2 MB.
- **Reference rules** (`/guide`): complete expected behavior rules.
- **Edit JSON & compare runs**: expandable panel for testing minimal inputs, saving checkpoints, and copying output JSON.

See **REWIND Participant Guide.docx** for the problem statement, narrated walkthrough, repair goals, and submission checklist.

## Judging interface

`engine.run(batch)` returns `rows`, `cards`, and `export`. Forecasting runs offline and reproducibly with no external models or network calls.
