"""Fenêtre principale moderne de l'application."""

import tkinter as tk
from datetime import datetime

from config import (
    APP_NAME,
    COLOR_BACKGROUND,
    COLOR_MUTED,
    COLOR_PRIMARY,
    COLOR_SIDEBAR,
    COLOR_SIDEBAR_HOVER,
    COLOR_TEXT,
    MIN_WINDOW_HEIGHT,
    MIN_WINDOW_WIDTH,
    WINDOW_SIZE,
)
from database.database_manager import DatabaseManager
from ui.customers_view import CustomersView
from ui.dashboard_view import DashboardView
from ui.orders_view import OrdersView
from ui.products_view import ProductsView
from ui.theme import configure_theme


class MainWindow:
    """Fenêtre avec barre latérale et vues métier séparées."""

    def __init__(self, database: DatabaseManager) -> None:
        self.__root = tk.Tk()
        self.__root.title(APP_NAME)
        self.__root.geometry(WINDOW_SIZE)
        self.__root.minsize(MIN_WINDOW_WIDTH, MIN_WINDOW_HEIGHT)
        configure_theme(self.__root)

        self.__root.grid_rowconfigure(0, weight=1)
        self.__root.grid_columnconfigure(1, weight=1)

        self.__sidebar = tk.Frame(self.__root, background=COLOR_SIDEBAR, width=225)
        self.__sidebar.grid(row=0, column=0, sticky="nsew")
        self.__sidebar.grid_propagate(False)

        self.__content = tk.Frame(self.__root, background=COLOR_BACKGROUND)
        self.__content.grid(row=0, column=1, sticky="nsew")
        self.__content.grid_rowconfigure(1, weight=1)
        self.__content.grid_columnconfigure(0, weight=1)

        self.__page_title = tk.StringVar(value="Tableau de bord")
        self.__build_sidebar()
        self.__build_header()

        self.__page_container = tk.Frame(
            self.__content,
            background=COLOR_BACKGROUND,
            padx=22,
            pady=18,
        )
        self.__page_container.grid(row=1, column=0, sticky="nsew")
        self.__page_container.grid_rowconfigure(0, weight=1)
        self.__page_container.grid_columnconfigure(0, weight=1)

        self.__pages = {
            "dashboard": DashboardView(self.__page_container, database),
            "customers": CustomersView(
                self.__page_container,
                database,
                self.refresh_all,
            ),
            "products": ProductsView(
                self.__page_container,
                database,
                self.refresh_all,
            ),
            "orders": OrdersView(
                self.__page_container,
                database,
                self.refresh_all,
            ),
        }
        for page in self.__pages.values():
            page.grid(row=0, column=0, sticky="nsew")

        self.__nav_buttons: dict[str, tk.Button] = {}
        self.__create_navigation_buttons()
        self.show_page("dashboard", "Tableau de bord")
        self.refresh_all()

    def __build_sidebar(self) -> None:
        brand = tk.Frame(self.__sidebar, background=COLOR_SIDEBAR)
        brand.pack(fill="x", padx=20, pady=(24, 28))
        tk.Label(
            brand,
            text="AMM",
            background=COLOR_PRIMARY,
            foreground="white",
            font=("Segoe UI", 15, "bold"),
            padx=9,
            pady=5,
        ).pack(side="left")
        tk.Label(
            brand,
            text="GROUP",
            background=COLOR_SIDEBAR,
            foreground="white",
            font=("Segoe UI", 17, "bold"),
        ).pack(side="left", padx=(8, 0))

        tk.Label(
            self.__sidebar,
            text="GESTION COMMERCIALE",
            background=COLOR_SIDEBAR,
            foreground="#94A3B8",
            font=("Segoe UI", 8, "bold"),
        ).pack(anchor="w", padx=22, pady=(0, 10))

        self.__nav_container = tk.Frame(self.__sidebar, background=COLOR_SIDEBAR)
        self.__nav_container.pack(fill="x")

        bottom = tk.Frame(self.__sidebar, background=COLOR_SIDEBAR)
        bottom.pack(side="bottom", fill="x", padx=20, pady=20)
        tk.Label(
            bottom,
            text="Projet POO Python",
            background=COLOR_SIDEBAR,
            foreground="#94A3B8",
            font=("Segoe UI", 9),
        ).pack(anchor="w")
        tk.Label(
            bottom,
            text="Version 4.0",
            background=COLOR_SIDEBAR,
            foreground="#64748B",
            font=("Segoe UI", 8),
        ).pack(anchor="w", pady=(3, 0))

    def __create_navigation_buttons(self) -> None:
        items = (
            ("dashboard", "Tableau de bord"),
            ("customers", "Clients"),
            ("products", "Produits et stock"),
            ("orders", "Commandes"),
        )
        for key, label in items:
            button = tk.Button(
                self.__nav_container,
                text=label,
                anchor="w",
                relief="flat",
                borderwidth=0,
                background=COLOR_SIDEBAR,
                foreground="#CBD5E1",
                activebackground=COLOR_SIDEBAR_HOVER,
                activeforeground="white",
                font=("Segoe UI", 10, "bold"),
                padx=22,
                pady=12,
                cursor="hand2",
                command=lambda page_key=key, title=label: self.show_page(
                    page_key, title
                ),
            )
            button.pack(fill="x", pady=1)
            self.__nav_buttons[key] = button

    def __build_header(self) -> None:
        header = tk.Frame(
            self.__content,
            background="white",
            height=76,
            highlightbackground="#E5E7EB",
            highlightthickness=1,
        )
        header.grid(row=0, column=0, sticky="ew")
        header.grid_propagate(False)
        header.grid_columnconfigure(0, weight=1)

        title_box = tk.Frame(header, background="white")
        title_box.grid(row=0, column=0, sticky="w", padx=24, pady=14)
        tk.Label(
            title_box,
            textvariable=self.__page_title,
            background="white",
            foreground=COLOR_TEXT,
            font=("Segoe UI", 18, "bold"),
        ).pack(anchor="w")
        tk.Label(
            title_box,
            text="Suivi des clients, du stock et des commandes",
            background="white",
            foreground=COLOR_MUTED,
            font=("Segoe UI", 9),
        ).pack(anchor="w", pady=(2, 0))

        date_text = datetime.now().strftime("%d/%m/%Y")
        tk.Label(
            header,
            text=date_text,
            background="white",
            foreground=COLOR_MUTED,
            font=("Segoe UI", 10, "bold"),
        ).grid(row=0, column=1, sticky="e", padx=24)

    def show_page(self, page_key: str, title: str) -> None:
        """Affiche la vue sélectionnée et actualise la navigation."""
        self.__page_title.set(title)
        self.__pages[page_key].tkraise()
        for key, button in self.__nav_buttons.items():
            if key == page_key:
                button.configure(background=COLOR_PRIMARY, foreground="white")
            else:
                button.configure(
                    background=COLOR_SIDEBAR,
                    foreground="#CBD5E1",
                )
        self.__pages[page_key].refresh()

    def refresh_all(self) -> None:
        """Actualise toutes les vues après une modification des données."""
        for page in self.__pages.values():
            page.refresh()

    def run(self) -> None:
        """Démarre la boucle principale Tkinter."""
        self.__root.mainloop()
