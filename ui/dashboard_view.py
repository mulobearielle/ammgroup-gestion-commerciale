"""Vue du tableau de bord."""

import tkinter as tk
from tkinter import ttk

from config import COLOR_BACKGROUND, COLOR_CARD, COLOR_MUTED, COLOR_PRIMARY, COLOR_TEXT
from database.database_manager import DatabaseManager
from services.customer_service import CustomerService
from services.order_service import OrderService
from services.product_service import ProductService
from ui.helpers import create_card, format_currency


class DashboardView(tk.Frame):
    """Présente les principaux indicateurs de l'activité."""

    def __init__(self, parent, database: DatabaseManager) -> None:
        super().__init__(parent, background=COLOR_BACKGROUND)
        self.__customer_service = CustomerService(database)
        self.__product_service = ProductService(database)
        self.__order_service = OrderService(database)
        self.__values: dict[str, tk.StringVar] = {}
        self.__build()

    def __build(self) -> None:
        cards = tk.Frame(self, background=COLOR_BACKGROUND)
        cards.pack(fill="x", pady=(0, 18))
        for column, (key, title, subtitle) in enumerate(
            (
                ("customers", "Clients", "Clients enregistrés"),
                ("stock", "Stock total", "Sacs disponibles"),
                ("pending", "À traiter", "En attente ou validées"),
                ("revenue", "Chiffre d'affaires", "Commandes livrées"),
            )
        ):
            cards.grid_columnconfigure(column, weight=1)
            card = create_card(cards, 16)
            card.grid(row=0, column=column, sticky="nsew", padx=(0 if column == 0 else 6, 6))
            tk.Frame(card, height=4, background=COLOR_PRIMARY).pack(fill="x", pady=(0, 14))
            tk.Label(
                card,
                text=title,
                background=COLOR_CARD,
                foreground=COLOR_MUTED,
                font=("Segoe UI", 9, "bold"),
            ).pack(anchor="w")
            variable = tk.StringVar(value="0")
            tk.Label(
                card,
                textvariable=variable,
                background=COLOR_CARD,
                foreground=COLOR_TEXT,
                font=("Segoe UI", 21, "bold"),
            ).pack(anchor="w", pady=(8, 2))
            tk.Label(
                card,
                text=subtitle,
                background=COLOR_CARD,
                foreground=COLOR_MUTED,
                font=("Segoe UI", 8),
            ).pack(anchor="w")
            self.__values[key] = variable

        recent_card = create_card(self)
        recent_card.pack(fill="both", expand=True)
        tk.Label(
            recent_card,
            text="Livraisons récentes",
            background=COLOR_CARD,
            foreground=COLOR_TEXT,
            font=("Segoe UI", 12, "bold"),
        ).pack(anchor="w")
        tk.Label(
            recent_card,
            text="Les cinq dernières commandes confirmées livrées.",
            background=COLOR_CARD,
            foreground=COLOR_MUTED,
            font=("Segoe UI", 9),
        ).pack(anchor="w", pady=(2, 12))

        table_frame = tk.Frame(recent_card, background=COLOR_CARD)
        table_frame.pack(fill="both", expand=True)
        columns = ("number", "date", "customer", "items", "total", "status")
        self.__tree = ttk.Treeview(table_frame, columns=columns, show="headings")
        headings = {
            "number": "N° commande",
            "date": "Date",
            "customer": "Client",
            "items": "Articles",
            "total": "Total",
            "status": "Statut",
        }
        for key, label in headings.items():
            self.__tree.heading(key, text=label)
        self.__tree.column("number", width=125, anchor="center")
        self.__tree.column("date", width=140, anchor="center")
        self.__tree.column("items", width=80, anchor="center")
        self.__tree.column("total", width=130, anchor="e")
        self.__tree.column("status", width=110, anchor="center")
        self.__tree.pack(fill="both", expand=True)

    def refresh(self) -> None:
        """Recharge les indicateurs et les commandes récentes."""
        self.__values["customers"].set(str(self.__customer_service.count_customers()))
        self.__values["stock"].set(str(self.__product_service.total_stock()))
        self.__values["pending"].set(str(self.__order_service.count_pending_orders()))
        self.__values["revenue"].set(
            format_currency(self.__order_service.total_revenue())
        )

        for item in self.__tree.get_children():
            self.__tree.delete(item)
        for order in self.__order_service.list_delivered_orders(limit=5):
            self.__tree.insert(
                "",
                "end",
                values=(
                    f"CMD-{order['id']:06d}",
                    str(order["order_date"])[:16],
                    order["customer_name"],
                    order["item_count"],
                    format_currency(order["total_amount"]),
                    str(order["status"]).replace("_", " "),
                ),
            )
