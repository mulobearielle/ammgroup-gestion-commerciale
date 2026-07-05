"""Vue de gestion des clients."""

import tkinter as tk
from tkinter import messagebox, ttk
from typing import Callable

from config import COLOR_BACKGROUND, COLOR_CARD, COLOR_MUTED, COLOR_TEXT
from database.database_manager import DatabaseManager
from exceptions.business_exceptions import BusinessError
from services.customer_service import CustomerService
from ui.helpers import create_card, field_label


class CustomersView(tk.Frame):
    """Permet d'enregistrer et de consulter les clients."""

    def __init__(
        self,
        parent,
        database: DatabaseManager,
        on_data_changed: Callable[[], None],
    ) -> None:
        super().__init__(parent, background=COLOR_BACKGROUND)
        self.__service = CustomerService(database)
        self.__on_data_changed = on_data_changed
        self.__build()

    def __build(self) -> None:
        form_card = create_card(self)
        form_card.pack(fill="x", pady=(0, 16))

        tk.Label(
            form_card,
            text="Nouveau client",
            background=COLOR_CARD,
            foreground=COLOR_TEXT,
            font=("Segoe UI", 12, "bold"),
        ).grid(row=0, column=0, columnspan=4, sticky="w")
        tk.Label(
            form_card,
            text="Le numéro de téléphone accepte uniquement des chiffres.",
            background=COLOR_CARD,
            foreground=COLOR_MUTED,
            font=("Segoe UI", 9),
        ).grid(row=1, column=0, columnspan=4, sticky="w", pady=(2, 14))

        field_label(form_card, "Nom complet", 2, 0)
        field_label(form_card, "Téléphone", 2, 1)
        field_label(form_card, "Adresse", 2, 2)

        self.__name_entry = ttk.Entry(form_card)
        phone_validation = (self.register(self.__validate_phone_input), "%P")
        self.__phone_entry = ttk.Entry(
            form_card,
            validate="key",
            validatecommand=phone_validation,
        )
        self.__address_entry = ttk.Entry(form_card)

        self.__name_entry.grid(row=3, column=0, sticky="ew", padx=(0, 10))
        self.__phone_entry.grid(row=3, column=1, sticky="ew", padx=(0, 10))
        self.__address_entry.grid(row=3, column=2, sticky="ew", padx=(0, 10))
        ttk.Button(
            form_card,
            text="Enregistrer le client",
            style="Primary.TButton",
            command=self.__save_customer,
        ).grid(row=3, column=3, sticky="ew")

        for column in range(3):
            form_card.grid_columnconfigure(column, weight=1)

        list_card = create_card(self)
        list_card.pack(fill="both", expand=True)
        tk.Label(
            list_card,
            text="Liste des clients",
            background=COLOR_CARD,
            foreground=COLOR_TEXT,
            font=("Segoe UI", 12, "bold"),
        ).pack(anchor="w")
        self.__count_label = tk.Label(
            list_card,
            text="0 client",
            background=COLOR_CARD,
            foreground=COLOR_MUTED,
            font=("Segoe UI", 9),
        )
        self.__count_label.pack(anchor="w", pady=(2, 12))

        table = tk.Frame(list_card, background=COLOR_CARD)
        table.pack(fill="both", expand=True)
        columns = ("id", "name", "phone", "address")
        self.__tree = ttk.Treeview(table, columns=columns, show="headings")
        scrollbar = ttk.Scrollbar(table, orient="vertical", command=self.__tree.yview)
        self.__tree.configure(yscrollcommand=scrollbar.set)
        for key, title in (
            ("id", "ID"),
            ("name", "Nom complet"),
            ("phone", "Téléphone"),
            ("address", "Adresse"),
        ):
            self.__tree.heading(key, text=title)
        self.__tree.column("id", width=60, anchor="center")
        self.__tree.column("name", width=250)
        self.__tree.column("phone", width=160, anchor="center")
        self.__tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    @staticmethod
    def __validate_phone_input(value: str) -> bool:
        """Autorise un champ vide ou un maximum de 10 chiffres."""
        return value == "" or (value.isdigit() and len(value) <= 10)

    def __save_customer(self) -> None:
        try:
            self.__service.create_customer(
                self.__name_entry.get(),
                self.__phone_entry.get(),
                self.__address_entry.get(),
            )
        except BusinessError as error:
            messagebox.showerror("Client non enregistré", str(error))
        except Exception as error:
            messagebox.showerror("Erreur inattendue", str(error))
        else:
            messagebox.showinfo("Succès", "Le client a été enregistré.")
            for entry in (
                self.__name_entry,
                self.__phone_entry,
                self.__address_entry,
            ):
                entry.delete(0, tk.END)
            self.__on_data_changed()
        finally:
            self.__name_entry.focus_set()

    def refresh(self) -> None:
        """Recharge la table des clients."""
        rows = self.__service.list_customers()
        for item in self.__tree.get_children():
            self.__tree.delete(item)
        for row in rows:
            self.__tree.insert(
                "",
                "end",
                values=(row["id"], row["name"], row["phone"], row["address"]),
            )
        suffix = "client" if len(rows) == 1 else "clients"
        self.__count_label.config(text=f"{len(rows)} {suffix}")
