import csv
from datetime import date
from tkinter import filedialog, messagebox

import customtkinter as ctk


def _askPath(name, extension):
    return filedialog.asksaveasfilename(
        defaultextension=extension,
        initialfile=f"{name}_{date.today()}{extension}",
        filetypes=[(extension[1:].upper(), f"*{extension}")])


def _safe(value):
    """Stop Excel from running a cell that starts like a formula."""
    text = str(value)
    if text[:1] in ("=", "+", "@") or (text[:1] == "-" and not text[1:2].isdigit()):
        return "'" + text
    return text


def _save(path, writeContent, encoding="utf-8-sig"):
    try:
        with open(path, "w", newline="", encoding=encoding) as file:
            writeContent(file)
    except PermissionError:
        messagebox.showerror("Export", "Close the file first, then try again.")
        return
    except OSError as error:
        messagebox.showerror("Export", f"Could not save the file: {error}")
        return
    messagebox.showinfo("Export", f"Saved:\n{path}")


def exportTable(table, name):
    """Export the rows currently displayed in a Treeview."""
    columns = table["columns"]
    rows = [[_safe(table.set(item, col)) for col in columns] for item in table.get_children()]
    if not rows:
        messagebox.showwarning("Export", "Nothing to export.")
        return
    path = _askPath(name, ".csv")
    if not path:
        return

    def write(file):
        writer = csv.writer(file, delimiter=";")       # Excel (French settings) uses ";"
        writer.writerow([table.heading(col)["text"] for col in columns])
        writer.writerows(rows)

    _save(path, write)


def exportTxt(name, sections):
    """sections: list of (title, text)."""
    path = _askPath(name, ".txt")
    if path:
        content = "\n\n".join(f"=== {title} ===\n{text}" for title, text in sections)
        _save(path, lambda file: file.write(content))


def addExportButton(parent, column, table, name):
    button = ctk.CTkButton(parent, text="CSV", width=60, height=34,
                           command=lambda: exportTable(table, name))
    button.grid(row=0, column=column, padx=(8, 0))
    return button