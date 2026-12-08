"""Personal Expense Tracker (Tkinter)

A simple desktop app for the SCAD assignment.
Run:  python expense_tracker.py

Features:
    - Add expenses (title, amount, category, type Needs/Wants)
    - Validation: title cannot be empty, amount must be a positive number
    - Expense list with Delete button
    - Live total updates after every add or delete
    - Keyboard shortcuts: Enter = Add, Escape = Clear, Ctrl+S = Save, Ctrl+O = Open, Ctrl+N = New
    - Menu bar: File (New, Open, Save, Exit), Help (About)
    - Save / Open .csv or .txt files
    - Confirmation dialogs on New and Exit
    - Status bar shows mouse position
    - Clock and "last saved" label update every second using after()

Design notes for students:
    - One class: ExpenseTracker (subclass of tk.Frame). No global variables.
    - Uses ONLY the grid layout manager (never mix pack and grid in the same parent).
    - Tk variables (StringVar, DoubleVar) connect widgets to data.
    - Each callback is short and does one job.
"""

import csv
import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from datetime import datetime


class ExpenseTracker(tk.Frame):
    """Main application window built as a tk.Frame subclass."""

    # Fixed lists used by the form
    CATEGORIES = ["Food", "Transport", "Bills", "Shopping", "Health", "Other"]
    COLUMNS = ("title", "amount", "category", "type")

    # Colour palette for the ttk styles (Tkinter's version of CSS colours)
    BG = "#f4f6f8"
    SURFACE = "#ffffff"
    TEXT = "#1f2933"
    MUTED = "#616e7c"
    ACCENT = "#2f80ed"
    ACCENT_ACTIVE = "#1c60c7"
    DANGER = "#e5484d"
    DANGER_ACTIVE = "#c93338"
    BORDER = "#d9e2ec"
    STRIPE = "#f0f4f8"

    def __init__(self, master=None):
        # Set up the frame and the root window
        super().__init__(master)
        self.master = master
        self.master.title("Personal Expense Tracker")
        self.master.geometry("720x520")

        # What happens when the user clicks the window close (X) button
        self.master.protocol("WM_DELETE_WINDOW", self.on_exit)

        # Data storage: a list of expense dictionaries
        self.expenses = []
        self.last_saved = "never"

        # Tk variables link widgets to Python values
        self.title_var = tk.StringVar()              # expense title text
        self.amount_var = tk.DoubleVar(value=0.0)    # expense amount
        self.category_var = tk.StringVar(value=self.CATEGORIES[0])  # chosen category
        self.type_var = tk.StringVar(value="Needs")  # Needs or Wants

        # Apply the "stylesheet" (ttk styles), then build the interface
        self._apply_styles()
        self._build_menu()
        self._build_ui()
        self._bind_events()
        self._tick()  # start the clock

    # ------------------------------------------------------------------
    # Styling (Tkinter's equivalent of a CSS stylesheet)
    # ------------------------------------------------------------------
    def _apply_styles(self):
        """Configure ttk widget styles: theme, fonts, colours, padding."""
        # Window background
        self.master.configure(bg=self.BG)
        self.configure(bg=self.BG)

        # 'clam' is the most themeable built-in theme, so custom colours apply
        style = ttk.Style(self)
        style.theme_use("clam")
        self.style = style

        base_font = ("Segoe UI", 10)
        bold_font = ("Segoe UI", 10, "bold")

        # Global defaults
        style.configure(".", font=base_font, background=self.BG, foreground=self.TEXT)
        style.configure("TFrame", background=self.BG)

        # Labels
        style.configure("TLabel", background=self.BG, foreground=self.TEXT)
        style.configure("Total.TLabel", font=("Segoe UI", 11, "bold"))
        style.configure("Clock.TLabel", foreground=self.MUTED)
        style.configure(
            "Status.TLabel",
            background=self.SURFACE, foreground=self.MUTED, padding=(8, 4),
        )

        # Group boxes ("cards")
        style.configure("TLabelframe", background=self.BG, bordercolor=self.BORDER)
        style.configure(
            "TLabelframe.Label",
            background=self.BG, foreground=self.ACCENT, font=bold_font,
        )

        # Buttons
        style.configure("TButton", padding=(10, 5))
        style.configure(
            "Accent.TButton",
            background=self.ACCENT, foreground="#ffffff", borderwidth=0,
        )
        style.map(
            "Accent.TButton",
            background=[("pressed", self.ACCENT_ACTIVE), ("active", self.ACCENT_ACTIVE)],
        )
        style.configure(
            "Danger.TButton",
            background=self.DANGER, foreground="#ffffff", borderwidth=0,
        )
        style.map(
            "Danger.TButton",
            background=[("pressed", self.DANGER_ACTIVE), ("active", self.DANGER_ACTIVE)],
        )

        # Input widgets
        style.configure("TEntry", fieldbackground=self.SURFACE, padding=4)
        style.configure("TSpinbox", fieldbackground=self.SURFACE, padding=4)
        style.configure("TCombobox", fieldbackground=self.SURFACE, padding=4)
        style.configure("TRadiobutton", background=self.BG)

        # Table
        style.configure(
            "Treeview",
            background=self.SURFACE, fieldbackground=self.SURFACE,
            rowheight=26, borderwidth=0,
        )
        style.configure(
            "Treeview.Heading",
            background=self.BG, foreground=self.MUTED,
            font=bold_font, relief="flat",
        )
        style.map(
            "Treeview",
            background=[("selected", self.ACCENT)],
            foreground=[("selected", "#ffffff")],
        )
        style.map("Treeview.Heading", background=[("active", self.BORDER)])

    # ------------------------------------------------------------------
    # Menu bar (File / Help)
    # ------------------------------------------------------------------
    def _build_menu(self):
        menubar = tk.Menu(self.master)

        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="New", command=self.new_file, accelerator="Ctrl+N")
        file_menu.add_command(label="Open", command=self.open_file, accelerator="Ctrl+O")
        file_menu.add_command(label="Save", command=self.save_file, accelerator="Ctrl+S")
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.on_exit)
        menubar.add_cascade(label="File", menu=file_menu)

        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="About", command=self.show_about)
        menubar.add_cascade(label="Help", menu=help_menu)

        # Attach the menu bar to the root window
        self.master.config(menu=menubar)

    # ------------------------------------------------------------------
    # User interface (all grid layout)
    # ------------------------------------------------------------------
    def _build_ui(self):
        # Place this frame inside the root window, stretching to fill it
        self.grid(row=0, column=0, sticky="nsew")
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        # ---- Top section: input form ----
        form = ttk.LabelFrame(self, text="Add Expense")
        form.grid(row=0, column=0, sticky="ew", padx=8, pady=6)
        form.columnconfigure(1, weight=1)

        # Title field
        ttk.Label(form, text="Title").grid(row=0, column=0, sticky="w", padx=4, pady=2)
        ttk.Entry(form, textvariable=self.title_var).grid(
            row=0, column=1, sticky="ew", padx=4, pady=2)

        # Amount field
        ttk.Label(form, text="Amount").grid(row=1, column=0, sticky="w", padx=4, pady=2)
        ttk.Spinbox(
            form, from_=0, to=100000, increment=0.5,
            textvariable=self.amount_var
        ).grid(row=1, column=1, sticky="ew", padx=4, pady=2)

        # Category dropdown
        ttk.Label(form, text="Category").grid(row=2, column=0, sticky="w", padx=4, pady=2)
        ttk.Combobox(
            form, textvariable=self.category_var,
            values=self.CATEGORIES, state="readonly"
        ).grid(row=2, column=1, sticky="ew", padx=4, pady=2)

        # Type radiobuttons (Needs / Wants)
        ttk.Label(form, text="Type").grid(row=3, column=0, sticky="w", padx=4, pady=2)
        ttk.Radiobutton(
            form, text="Needs", variable=self.type_var, value="Needs"
        ).grid(row=3, column=1, sticky="w", padx=4, pady=2)
        ttk.Radiobutton(
            form, text="Wants", variable=self.type_var, value="Wants"
        ).grid(row=4, column=1, sticky="w", padx=4, pady=2)

        # Add button spans both columns
        ttk.Button(
            form, text="Add", command=self.add_expense, style="Accent.TButton"
        ).grid(row=5, column=0, columnspan=2, pady=(8, 4))

        # ---- Middle section: expense list ----
        list_frame = ttk.LabelFrame(self, text="Expenses")
        list_frame.grid(row=1, column=0, sticky="nsew", padx=8, pady=6)
        list_frame.columnconfigure(0, weight=1)
        list_frame.rowconfigure(0, weight=1)

        # Treeview shows expenses in columns
        self.tree = ttk.Treeview(list_frame, columns=self.COLUMNS, show="headings")
        for col in self.COLUMNS:
            self.tree.heading(col, text=col.title())
            self.tree.column(col, width=140, anchor="w")
        # Zebra striping (alternating row colours)
        self.tree.tag_configure("odd", background=self.STRIPE)
        self.tree.tag_configure("even", background=self.SURFACE)
        self.tree.grid(row=0, column=0, sticky="nsew")

        # Scrollbar for the list
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.tree.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.tree.config(yscrollcommand=scrollbar.set)

        # Delete button under the list
        ttk.Button(
            list_frame, text="Delete Selected", command=self.delete_selected,
            style="Danger.TButton",
        ).grid(row=1, column=0, sticky="w", padx=4, pady=4)

        # ---- Bottom section: total + clock ----
        info = ttk.Frame(self)
        info.grid(row=2, column=0, sticky="ew", padx=8, pady=4)
        info.columnconfigure(1, weight=1)

        self.total_label = ttk.Label(info, text="Total: 0.00", style="Total.TLabel")
        self.total_label.grid(row=0, column=0, sticky="w")

        self.clock_label = ttk.Label(
            info, text="Clock: --:--:-- | Last saved: never", style="Clock.TLabel"
        )
        self.clock_label.grid(row=0, column=1, sticky="e")

        # Status bar at the very bottom
        self.status = ttk.Label(self, text="Ready", style="Status.TLabel", anchor="w")
        self.status.grid(row=3, column=0, sticky="ew")

    # ------------------------------------------------------------------
    # Events (keyboard + mouse)
    # ------------------------------------------------------------------
    def _bind_events(self):
        # Press Enter to add an expense
        self.master.bind("<Return>", lambda e: self.add_expense())
        # Press Escape to clear the form
        self.master.bind("<Escape>", lambda e: self.clear_form())
        # Keyboard shortcuts for File menu
        self.master.bind("<Control-s>", lambda e: self.save_file())
        self.master.bind("<Control-o>", lambda e: self.open_file())
        self.master.bind("<Control-n>", lambda e: self.new_file())
        # Double-click an item in the list to delete it
        self.tree.bind("<Double-1>", lambda e: self.delete_selected())
        # Track mouse movement in the status bar
        self.bind("<Motion>", self.on_motion)

    def on_motion(self, event):
        """Show the current mouse position in the status bar."""
        self.status.config(text=f"Mouse: ({event.x}, {event.y})")

    # ------------------------------------------------------------------
    # Core logic (add / clear / delete / total)
    # ------------------------------------------------------------------
    def add_expense(self):
        """Read the form, validate it, and add a new expense to the list."""
        title = self.title_var.get().strip()

        # Rule 1: title cannot be empty
        if not title:
            messagebox.showerror("Validation", "Title cannot be empty.")
            self.status.config(text="Error: empty title")
            return

        # Rule 2: amount must be a number
        try:
            amount = float(self.amount_var.get())
        except (ValueError, tk.TclError):
            messagebox.showerror("Validation", "Amount must be a number.")
            self.status.config(text="Error: invalid amount")
            return

        # Rule 3: amount must be positive
        if amount <= 0:
            messagebox.showwarning("Validation", "Amount must be positive.")
            self.status.config(text="Error: non-positive amount")
            return

        # Build the expense record and store it
        expense = {
            "title": title,
            "amount": amount,
            "category": self.category_var.get(),
            "type": self.type_var.get(),
        }
        self.expenses.append(expense)

        # Show it in the treeview list (with alternating row colour)
        self.tree.insert(
            "", "end",
            values=(title, f"{amount:.2f}", expense["category"], expense["type"]),
            tags=(self._row_tag(),),
        )

        # Update the running total and reset the form
        self._update_total()
        self.clear_form()
        self.status.config(text=f"Added: {title}")

    def clear_form(self):
        """Reset all input fields to their default values."""
        self.title_var.set("")
        self.amount_var.set(0.0)
        self.category_var.set(self.CATEGORIES[0])
        self.type_var.set("Needs")
        self.status.config(text="Form cleared")

    def delete_selected(self):
        """Remove the selected item(s) from the list and from memory."""
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Delete", "No item selected.")
            return

        for item in sel:
            idx = self.tree.index(item)   # position in the list
            self.tree.delete(item)        # remove from the screen
            if 0 <= idx < len(self.expenses):
                del self.expenses[idx]    # remove from memory

        self._update_total()
        self.status.config(text="Deleted selected")

    def _row_tag(self):
        """Zebra-stripe tag for the next table row (odd/even)."""
        return "odd" if len(self.tree.get_children()) % 2 else "even"

    def _update_total(self):
        """Recalculate and display the sum of all expense amounts."""
        total = sum(e["amount"] for e in self.expenses)
        self.total_label.config(text=f"Total: {total:.2f}")

    # ------------------------------------------------------------------
    # File operations (New / Save / Open)
    # ------------------------------------------------------------------
    def new_file(self):
        """Clear all data after asking the user to confirm."""
        if self.expenses and not messagebox.askyesno("New", "Clear all data?"):
            return
        self.expenses.clear()
        for item in self.tree.get_children():
            self.tree.delete(item)
        self._update_total()
        self.last_saved = "never"
        self._refresh_clock()
        self.status.config(text="New file")

    def save_file(self):
        """Open a save dialog and write expenses to a .csv / .txt file."""
        path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("Text files", "*.txt")],
        )
        if not path:  # user cancelled
            return
        try:
            with open(path, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(["Title", "Amount", "Category", "Type"])
                for e in self.expenses:
                    writer.writerow([e["title"], e["amount"], e["category"], e["type"]])
            self.last_saved = datetime.now().strftime("%H:%M:%S")
            self._refresh_clock()
            self.status.config(text=f"Saved: {os.path.basename(path)}")
        except OSError as exc:
            messagebox.showerror("Save", str(exc))

    def open_file(self):
        """Open a file dialog and load expenses from a .csv / .txt file."""
        path = filedialog.askopenfilename(
            filetypes=[("CSV files", "*.csv"), ("Text files", "*.txt")],
        )
        if not path:  # user cancelled
            return
        try:
            with open(path, newline="", encoding="utf-8") as f:
                reader = csv.reader(f)
                rows = list(reader)

            # Skip the header row if present
            if rows and rows[0] and rows[0][0].lower() == "title":
                rows = rows[1:]

            # Clear current data before loading
            self.expenses.clear()
            for item in self.tree.get_children():
                self.tree.delete(item)

            for r in rows:
                if not r:
                    continue
                title = r[0]
                amount = float(r[1])
                category = r[2] if len(r) > 2 else self.CATEGORIES[0]
                etype = r[3] if len(r) > 3 else "Needs"
                self.expenses.append({"title": title, "amount": amount,
                                      "category": category, "type": etype})
                self.tree.insert(
                    "", "end",
                    values=(title, f"{amount:.2f}", category, etype),
                    tags=(self._row_tag(),),
                )
            self._update_total()
            self.status.config(text=f"Opened: {os.path.basename(path)}")
        except (OSError, ValueError) as exc:
            messagebox.showerror("Open", str(exc))

    # ------------------------------------------------------------------
    # Exit / About
    # ------------------------------------------------------------------
    def on_exit(self):
        """Ask for confirmation before closing the window."""
        if messagebox.askyesno("Exit", "Are you sure you want to exit?"):
            self.master.destroy()

    def show_about(self):
        """Show a small About dialog."""
        messagebox.showinfo(
            "About", "Personal Expense Tracker\nTkinter demo for SCAD assignment."
        )

    # ------------------------------------------------------------------
    # Timer: clock / last-saved label updates every second
    # ------------------------------------------------------------------
    def _tick(self):
        """Schedule the clock refresh once per second."""
        self._refresh_clock()
        self.after(1000, self._tick)

    def _refresh_clock(self):
        """Update the clock text with the current time."""
        now = datetime.now().strftime("%H:%M:%S")
        self.clock_label.config(text=f"Clock: {now} | Last saved: {self.last_saved}")


# ----------------------------------------------------------------------
# Entry point
# ----------------------------------------------------------------------
def main():
    root = tk.Tk()
    app = ExpenseTracker(master=root)
    root.mainloop()


if __name__ == "__main__":
    main()