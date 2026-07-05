"""Vue de gestion des produits et du stock."""

import tkinter as tk
from tkinter import messagebox, ttk
from typing import Callable

from config import COLOR_BACKGROUND, COLOR_CARD, COLOR_MUTED, COLOR_TEXT
from database.database_manager import DatabaseManager
from exceptions.business_exceptions import BusinessError
from services.product_service import ProductService
from ui.helpers import create_card, field_label, format_currency


class ProductsView(tk.Frame):
    """Permet d'ajouter des produits et de réapprovisionner le stock."""

    def __init__(
        self,
        parent,
        database: DatabaseManager,
        on_data_changed: Callable[[], None],
    ) -> None:
        super().__init__(parent, background=COLOR_BACKGROUND)
        self.__service = ProductService(database)
        self.__on_data_changed = on_data_changed
        self.__build()

    def __build(self) -> None:
        form_card = create_card(self)
        form_card.pack(fill="x", pady=(0, 16))
        tk.Label(
            form_card,
            text="Nouveau produit",
            background=COLOR_CARD,
            foreground=COLOR_TEXT,
            font=("Segoe UI", 12, "bold"),
        ).grid(row=0, column=0, columnspan=4, sticky="w")
        tk.Label(
            form_card,
            text="Enregistrez les formats de sacs vendus par AMMGROUP.",
            background=COLOR_CARD,
            foreground=COLOR_MUTED,
            font=("Segoe UI", 9),
        ).grid(row=1, column=0, columnspan=4, sticky="w", pady=(2, 14))

        field_label(form_card, "Nom du produit", 2, 0)
        field_label(form_card, "Prix unitaire (FC)", 2, 1)
        field_label(form_card, "Stock initial", 2, 2)
        self.__name_entry = ttk.Entry(form_card)
        self.__price_entry = ttk.Entry(form_card)
        self.__stock_entry = ttk.Entry(form_card)
        self.__name_entry.grid(row=3, column=0, sticky="ew", padx=(0, 10))
        self.__price_entry.grid(row=3, column=1, sticky="ew", padx=(0, 10))
        self.__stock_entry.grid(row=3, column=2, sticky="ew", padx=(0, 10))
        ttk.Button(
            form_card,
            text="Enregistrer le produit",
            style="Primary.TButton",
            command=self.__save_product,
        ).grid(row=3, column=3, sticky="ew")
        for column in range(3):
            form_card.grid_columnconfigure(column, weight=1)

        list_card = create_card(self)
        list_card.pack(fill="both", expand=True)
        header = tk.Frame(list_card, background=COLOR_CARD)
        header.pack(fill="x", pady=(0, 12))
        tk.Label(
            header,
            text="Produits et stock",
            background=COLOR_CARD,
            foreground=COLOR_TEXT,
            font=("Segoe UI", 12, "bold"),
        ).pack(side="left")

        restock_frame = tk.Frame(header, background=COLOR_CARD)
        restock_frame.pack(side="right")
        tk.Label(
            restock_frame,
            text="Quantité :",
            background=COLOR_CARD,
            foreground=COLOR_MUTED,
            font=("Segoe UI", 9),
        ).pack(side="left", padx=(0, 6))
        self.__restock_entry = ttk.Entry(restock_frame, width=10)
        self.__restock_entry.pack(side="left", padx=(0, 8))
        ttk.Button(
            restock_frame,
            text="Réapprovisionner",
            style="Secondary.TButton",
            command=self.__restock_selected,
        ).pack(side="left")

        table = tk.Frame(list_card, background=COLOR_CARD)
        table.pack(fill="both", expand=True)
        columns = ("id", "name", "price", "stock", "state")
        self.__tree = ttk.Treeview(table, columns=columns, show="headings")
        scrollbar = ttk.Scrollbar(table, orient="vertical", command=self.__tree.yview)
        self.__tree.configure(yscrollcommand=scrollbar.set)
        for key, title in (
            ("id", "ID"),
            ("name", "Produit"),
            ("price", "Prix unitaire"),
            ("stock", "Stock disponible"),
            ("state", "État"),
        ):
            self.__tree.heading(key, text=title)
        self.__tree.column("id", width=60, anchor="center")
        self.__tree.column("price", width=150, anchor="e")
        self.__tree.column("stock", width=140, anchor="center")
        self.__tree.column("state", width=110, anchor="center")
        self.__tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def __save_product(self) -> None:
        try:
            price = float(self.__price_entry.get().replace(" ", ""))
            stock = int(self.__stock_entry.get())
            self.__service.create_product(self.__name_entry.get(), price, stock)
        except ValueError:
            messagebox.showerror(
                "Produit non enregistré",
                "Le prix et le stock doivent être des nombres valides.",
            )
        except BusinessError as error:
            messagebox.showerror("Produit non enregistré", str(error))
        except Exception as error:
            messagebox.showerror("Erreur inattendue", str(error))
        else:
            messagebox.showinfo("Succès", "Le produit a été enregistré.")
            for entry in (
                self.__name_entry,
                self.__price_entry,
                self.__stock_entry,
            ):
                entry.delete(0, tk.END)
            self.__on_data_changed()
        finally:
            self.__name_entry.focus_set()

    def __restock_selected(self) -> None:
        selected = self.__tree.selection()
        if not selected:
            messagebox.showwarning(
                "Aucun produit",
                "Sélectionnez d'abord un produit dans la liste.",
            )
            return
        try:
            product_id = int(self.__tree.item(selected[0], "values")[0])
            quantity = int(self.__restock_entry.get())
            self.__service.restock_product(product_id, quantity)
        except ValueError:
            messagebox.showerror("Quantité invalide", "Saisissez un nombre entier.")
        except BusinessError as error:
            messagebox.showerror("Réapprovisionnement impossible", str(error))
        else:
            self.__restock_entry.delete(0, tk.END)
            messagebox.showinfo("Succès", "Le stock a été mis à jour.")
            self.__on_data_changed()

    def refresh(self) -> None:
        """Recharge la table des produits."""
        rows = self.__service.list_products()
        for item in self.__tree.get_children():
            self.__tree.delete(item)
        for row in rows:
            stock = int(row["stock_quantity"])
            state = "Stock faible" if stock <= 10 else "Disponible"
            self.__tree.insert(
                "",
                "end",
                values=(
                    row["id"],
                    row["name"],
                    format_currency(row["unit_price"]),
                    stock,
                    state,
                ),
            )
