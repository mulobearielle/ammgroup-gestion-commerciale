"""Thème graphique commun de l'application."""

import tkinter as tk
from tkinter import ttk

from config import (
    COLOR_BACKGROUND,
    COLOR_BORDER,
    COLOR_CARD,
    COLOR_DANGER,
    COLOR_MUTED,
    COLOR_PRIMARY,
    COLOR_PRIMARY_DARK,
    COLOR_SUCCESS,
    COLOR_TEXT,
)


def configure_theme(root: tk.Tk) -> None:
    """Configure les styles ttk utilisés par toutes les vues."""
    root.configure(background=COLOR_BACKGROUND)
    style = ttk.Style(root)
    style.theme_use("clam")

    style.configure(
        "TFrame",
        background=COLOR_BACKGROUND,
    )
    style.configure(
        "Card.TFrame",
        background=COLOR_CARD,
        relief="flat",
    )
    style.configure(
        "TLabel",
        background=COLOR_BACKGROUND,
        foreground=COLOR_TEXT,
        font=("Segoe UI", 10),
    )
    style.configure(
        "Card.TLabel",
        background=COLOR_CARD,
        foreground=COLOR_TEXT,
        font=("Segoe UI", 10),
    )
    style.configure(
        "Muted.Card.TLabel",
        background=COLOR_CARD,
        foreground=COLOR_MUTED,
        font=("Segoe UI", 9),
    )
    style.configure(
        "Title.TLabel",
        background=COLOR_BACKGROUND,
        foreground=COLOR_TEXT,
        font=("Segoe UI", 20, "bold"),
    )
    style.configure(
        "Section.TLabel",
        background=COLOR_CARD,
        foreground=COLOR_TEXT,
        font=("Segoe UI", 12, "bold"),
    )
    style.configure(
        "Value.Card.TLabel",
        background=COLOR_CARD,
        foreground=COLOR_TEXT,
        font=("Segoe UI", 24, "bold"),
    )
    style.configure(
        "Primary.TButton",
        background=COLOR_PRIMARY,
        foreground="white",
        borderwidth=0,
        padding=(16, 9),
        font=("Segoe UI", 10, "bold"),
    )
    style.map(
        "Primary.TButton",
        background=[("active", COLOR_PRIMARY_DARK), ("pressed", COLOR_PRIMARY_DARK)],
    )
    style.configure(
        "Secondary.TButton",
        background="#E5E7EB",
        foreground=COLOR_TEXT,
        borderwidth=0,
        padding=(13, 8),
        font=("Segoe UI", 9, "bold"),
    )
    style.map("Secondary.TButton", background=[("active", "#D1D5DB")])
    style.configure(
        "Success.TButton",
        background=COLOR_SUCCESS,
        foreground="white",
        borderwidth=0,
        padding=(13, 8),
        font=("Segoe UI", 9, "bold"),
    )
    style.map("Success.TButton", background=[("active", "#166534")])
    style.configure(
        "SuccessLarge.TButton",
        background=COLOR_SUCCESS,
        foreground="white",
        borderwidth=0,
        padding=(18, 11),
        font=("Segoe UI", 10, "bold"),
    )
    style.map(
        "SuccessLarge.TButton",
        background=[("active", "#166534"), ("pressed", "#14532D")],
    )
    style.configure(
        "Danger.TButton",
        background=COLOR_DANGER,
        foreground="white",
        borderwidth=0,
        padding=(13, 8),
        font=("Segoe UI", 9, "bold"),
    )
    style.map("Danger.TButton", background=[("active", "#991B1B")])
    style.configure(
        "TEntry",
        fieldbackground="white",
        bordercolor=COLOR_BORDER,
        lightcolor=COLOR_BORDER,
        darkcolor=COLOR_BORDER,
        padding=8,
    )
    style.configure(
        "TCombobox",
        fieldbackground="white",
        background="white",
        bordercolor=COLOR_BORDER,
        padding=7,
    )
    style.map(
        "TCombobox",
        fieldbackground=[("readonly", "white")],
        selectbackground=[("readonly", "white")],
        selectforeground=[("readonly", COLOR_TEXT)],
    )
    style.configure(
        "Treeview",
        background="white",
        fieldbackground="white",
        foreground=COLOR_TEXT,
        rowheight=31,
        borderwidth=0,
        font=("Segoe UI", 9),
    )
    style.configure(
        "Treeview.Heading",
        background="#F9FAFB",
        foreground=COLOR_MUTED,
        relief="flat",
        font=("Segoe UI", 9, "bold"),
        padding=(8, 8),
    )
    style.map("Treeview.Heading", background=[("active", "#F3F4F6")])
    style.map(
        "Treeview",
        background=[("selected", "#FEF3C7")],
        foreground=[("selected", COLOR_TEXT)],
    )
