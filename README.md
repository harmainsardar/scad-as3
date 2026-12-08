# Personal Expense Tracker

A small desktop app built with Tkinter for the SCAD Software Construction & Development assignment. Refactored to align with **Week 14: Tkinter GUI Event Programming** lecture material.

## What it does
- Add expenses with title, amount, category, and type (Needs/Wants).
- Validates input (non-empty title, positive amount).
- Shows expenses in a table with a Delete button.
- Live total updates on add/delete.
- Keyboard shortcuts: Enter adds, Escape clears, Ctrl+S save, Ctrl+O open, Ctrl+N new.
- Menu bar: File (New, Open, Save, Exit) and Help (About).
- Save/Open `.csv` or `.txt` files via dialogs.
- Confirmation dialogs on New and Exit.
- Status bar shows mouse position and last action.
- Clock + last-saved label refreshed with `after()`.
- Styled with `ttk.Style` (custom theme, fonts, colours, zebra-striped table).

## Week 14 alignment
- **Imports:** `import tkinter as tk`, `from tkinter import ttk, filedialog, messagebox` (no `from tkinter import *`).
- **Class-based design:** `ExpenseTracker(tk.Frame)` subclass, no global variables.
- **Layout:** `grid` only — no mixing `pack`/`grid` in the same parent; `sticky`, `columnspan`, `columnconfigure(weight=1)` used for responsive resizing.
- **Events:** `command` for buttons; `bind` for `<Return>`, `<Escape>`, `<Motion>`, `<Control-s/o/n>`; handler receives the event object (`event.x`/`event.y`).
- **Timer:** `after()` drives the clock/last-saved label without freezing the UI.
- **Menus:** `tk.Menu` with `tearoff=0`, accelerators, bound shortcut keys, `root.config(menu=...)`.
- **Dialogs:** `messagebox` (showerror/showwarning/askyesno), `filedialog` (askopenfilename/asksaveasfilename), `WM_DELETE_WINDOW` handler on exit.
- **Short callbacks:** each handler is short; long work would be offloaded via `after()`.

## How to run
```
python expense_tracker.py
```
Requires Python 3 with Tkinter (included in standard library).

## Deliverables
- `expense_tracker.py` — the app
- `README.md` — what it does, how to run, features
- `screenshot1.png`, `screenshot2.png`, `screenshot3.png` — empty form, populated list, after delete