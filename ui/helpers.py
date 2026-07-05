"""Fonctions utilitaires pour l'interface graphique."""

import tkinter as tk
from tkinter import ttk

from config import COLOR_CARD, COLOR_MUTED, COLOR_PRIMARY, COLOR_TEXT, CURRENCY


def format_currency(value: float) -> str:
    """Formate un montant avec des espaces comme séparateurs de milliers."""
    formatted = f"{float(value):,.0f}".replace(",", " ")
    return f"{formatted} {CURRENCY}"


def create_card(parent, padding: int = 18) -> tk.Frame:
    """Crée un cadre blanc utilisé comme carte visuelle."""
    return tk.Frame(
        parent,
        background=COLOR_CARD,
        highlightbackground="#E5E7EB",
        highlightthickness=1,
        padx=padding,
        pady=padding,
    )


def card_title(parent, text: str, subtitle: str = "") -> None:
    """Ajoute un titre et éventuellement un sous-titre à une carte."""
    tk.Label(
        parent,
        text=text,
        background=COLOR_CARD,
        foreground=COLOR_TEXT,
        font=("Segoe UI", 12, "bold"),
    ).pack(anchor="w")
    if subtitle:
        tk.Label(
            parent,
            text=subtitle,
            background=COLOR_CARD,
            foreground=COLOR_MUTED,
            font=("Segoe UI", 9),
        ).pack(anchor="w", pady=(2, 12))


def field_label(parent, text: str, row: int, column: int) -> None:
    """Ajoute un libellé de champ dans une grille."""
    tk.Label(
        parent,
        text=text,
        background=COLOR_CARD,
        foreground=COLOR_MUTED,
        font=("Segoe UI", 9, "bold"),
    ).grid(row=row, column=column, sticky="w", pady=(0, 5))


def make_scrollable_tree(parent, columns: tuple[str, ...]) -> tuple[ttk.Treeview, ttk.Scrollbar]:
    """Crée une table avec barre de défilement verticale."""
    tree = ttk.Treeview(parent, columns=columns, show="headings")
    scrollbar = ttk.Scrollbar(parent, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=scrollbar.set)
    return tree, scrollbar


def accent_bar(parent) -> tk.Frame:
    """Crée une petite barre décorative orange."""
    return tk.Frame(parent, background=COLOR_PRIMARY, width=5)
