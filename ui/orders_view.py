"""Vue de création, traitement et historique des commandes."""

import tkinter as tk
from tkinter import messagebox, ttk
from typing import Callable

from config import COLOR_BACKGROUND, COLOR_CARD, COLOR_MUTED, COLOR_PRIMARY, COLOR_TEXT
from database.database_manager import DatabaseManager
from exceptions.business_exceptions import BusinessError
from services.customer_service import CustomerService
from services.order_service import OrderService
from services.product_service import ProductService
from ui.helpers import create_card, field_label, format_currency


class OrdersView(tk.Frame):
    """Gère le cycle : création, validation, livraison et historique."""

    def __init__(
        self,
        parent,
        database: DatabaseManager,
        on_data_changed: Callable[[], None],
    ) -> None:
        super().__init__(parent, background=COLOR_BACKGROUND)
        self.__customer_service = CustomerService(database)
        self.__product_service = ProductService(database)
        self.__order_service = OrderService(database)
        self.__on_data_changed = on_data_changed
        self.__items: list[dict] = []
        self.__customer_map: dict[str, int] = {}
        self.__product_map: dict[str, dict] = {}
        self.__build()

    def __build(self) -> None:
        # La zone de création conserve toujours sa hauteur naturelle.
        # Cela évite que le bouton d'enregistrement soit masqué lorsque
        # la fenêtre est redimensionnée ou lorsque le tableau s'agrandit.
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        creation_card = create_card(self, 14)
        tracking_card = create_card(self, 12)
        creation_card.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        tracking_card.grid(row=1, column=0, sticky="nsew")

        self.__build_creation_card(creation_card)
        self.__build_tracking_card(tracking_card)

    def __build_creation_card(self, parent: tk.Frame) -> None:
        title_row = tk.Frame(parent, background=COLOR_CARD)
        title_row.pack(fill="x", pady=(0, 10))
        title_box = tk.Frame(title_row, background=COLOR_CARD)
        title_box.pack(side="left")
        tk.Label(
            title_box,
            text="Nouvelle commande",
            background=COLOR_CARD,
            foreground=COLOR_TEXT,
            font=("Segoe UI", 12, "bold"),
        ).pack(anchor="w")
        tk.Label(
            title_box,
            text="La commande créée commence au statut EN ATTENTE.",
            background=COLOR_CARD,
            foreground=COLOR_MUTED,
            font=("Segoe UI", 8),
        ).pack(anchor="w", pady=(2, 0))

        self.__total_label = tk.Label(
            title_row,
            text="Total : 0 FC",
            background=COLOR_CARD,
            foreground=COLOR_PRIMARY,
            font=("Segoe UI", 15, "bold"),
        )
        self.__total_label.pack(side="right")

        controls = tk.Frame(parent, background=COLOR_CARD)
        controls.pack(fill="x")
        for column, weight in enumerate((2, 2, 1, 0)):
            controls.grid_columnconfigure(column, weight=weight)

        field_label(controls, "Client", 0, 0)
        field_label(controls, "Produit", 0, 1)
        field_label(controls, "Quantité", 0, 2)

        self.__customer_combo = ttk.Combobox(controls, state="readonly")
        self.__product_combo = ttk.Combobox(controls, state="readonly")
        self.__quantity_var = tk.StringVar(value="1")
        self.__quantity_entry = ttk.Entry(
            controls,
            textvariable=self.__quantity_var,
            width=10,
        )
        self.__customer_combo.grid(row=1, column=0, sticky="ew", padx=(0, 10))
        self.__product_combo.grid(row=1, column=1, sticky="ew", padx=(0, 10))
        self.__quantity_entry.grid(row=1, column=2, sticky="ew", padx=(0, 10))
        ttk.Button(
            controls,
            text="Ajouter",
            style="Primary.TButton",
            command=self.__add_product,
        ).grid(row=1, column=3, sticky="ew")

        cart_frame = tk.Frame(parent, background=COLOR_CARD)
        cart_frame.pack(fill="both", expand=True, pady=(12, 8))
        columns = ("product", "price", "quantity", "subtotal")
        self.__cart_tree = ttk.Treeview(
            cart_frame,
            columns=columns,
            show="headings",
            height=4,
        )
        for key, title in (
            ("product", "Produit"),
            ("price", "Prix unitaire"),
            ("quantity", "Quantité"),
            ("subtotal", "Sous-total"),
        ):
            self.__cart_tree.heading(key, text=title)
        self.__cart_tree.column("price", width=130, anchor="e")
        self.__cart_tree.column("quantity", width=90, anchor="center")
        self.__cart_tree.column("subtotal", width=140, anchor="e")
        self.__cart_tree.pack(side="left", fill="both", expand=True)
        scrollbar = ttk.Scrollbar(
            cart_frame,
            orient="vertical",
            command=self.__cart_tree.yview,
        )
        self.__cart_tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")

        footer = tk.Frame(
            parent,
            background="#F8FAFC",
            highlightbackground="#E5E7EB",
            highlightthickness=1,
            padx=10,
            pady=8,
        )
        footer.pack(fill="x", pady=(4, 0))
        footer.grid_columnconfigure(1, weight=1)

        fee_frame = tk.Frame(footer, background="#F8FAFC")
        fee_frame.grid(row=0, column=0, sticky="w")
        self.__delivery_var = tk.StringVar(value="0")
        self.__handling_var = tk.StringVar(value="0")
        for variable in (self.__delivery_var, self.__handling_var):
            variable.trace_add("write", lambda *_args: self.__update_total())

        tk.Label(
            fee_frame,
            text="Frais de livraison",
            background="#F8FAFC",
            foreground=COLOR_MUTED,
            font=("Segoe UI", 8, "bold"),
        ).grid(row=0, column=0, sticky="w")
        tk.Label(
            fee_frame,
            text="Frais de manutention",
            background="#F8FAFC",
            foreground=COLOR_MUTED,
            font=("Segoe UI", 8, "bold"),
        ).grid(row=0, column=1, sticky="w", padx=(10, 0))
        ttk.Entry(
            fee_frame,
            textvariable=self.__delivery_var,
            width=14,
        ).grid(row=1, column=0, sticky="w")
        ttk.Entry(
            fee_frame,
            textvariable=self.__handling_var,
            width=14,
        ).grid(row=1, column=1, sticky="w", padx=(10, 0))

        instruction = tk.Label(
            footer,
            text=(
                "1. Ajoutez les articles au panier   "
                "2. Cliquez sur Enregistrer la commande"
            ),
            background="#F8FAFC",
            foreground=COLOR_MUTED,
            font=("Segoe UI", 8, "italic"),
        )
        instruction.grid(row=0, column=1, rowspan=2, padx=18, sticky="w")

        actions = tk.Frame(footer, background="#F8FAFC")
        actions.grid(row=0, column=2, rowspan=2, sticky="e")
        ttk.Button(
            actions,
            text="Retirer",
            style="Danger.TButton",
            command=self.__remove_selected_item,
        ).pack(side="left", padx=(0, 6))
        ttk.Button(
            actions,
            text="Vider le panier",
            style="Secondary.TButton",
            command=self.__clear_order,
        ).pack(side="left", padx=(0, 8))
        self.__save_order_button = ttk.Button(
            actions,
            text="ENREGISTRER LA COMMANDE",
            style="SuccessLarge.TButton",
            command=self.__save_order,
        )
        self.__save_order_button.pack(side="left")

    def __build_tracking_card(self, parent: tk.Frame) -> None:
        tk.Label(
            parent,
            text="Suivi des commandes",
            background=COLOR_CARD,
            foreground=COLOR_TEXT,
            font=("Segoe UI", 12, "bold"),
        ).pack(anchor="w")
        tk.Label(
            parent,
            text=(
                "Une commande rejoint l'historique uniquement après la confirmation "
                "de sa livraison."
            ),
            background=COLOR_CARD,
            foreground=COLOR_MUTED,
            font=("Segoe UI", 8),
        ).pack(anchor="w", pady=(2, 8))

        notebook = ttk.Notebook(parent)
        notebook.pack(fill="both", expand=True)

        active_tab = tk.Frame(notebook, background=COLOR_CARD, padx=8, pady=8)
        history_tab = tk.Frame(notebook, background=COLOR_CARD, padx=8, pady=8)
        notebook.add(active_tab, text="Commandes à traiter")
        notebook.add(history_tab, text="Historique des livraisons")

        self.__build_active_orders(active_tab)
        self.__build_delivery_history(history_tab)

    def __build_active_orders(self, parent: tk.Frame) -> None:
        actions = tk.Frame(parent, background=COLOR_CARD)
        actions.pack(fill="x", pady=(0, 8))
        tk.Label(
            actions,
            text="Processus : EN ATTENTE → VALIDÉE → LIVRÉE",
            background=COLOR_CARD,
            foreground=COLOR_MUTED,
            font=("Segoe UI", 9, "bold"),
        ).pack(side="left")
        self.__cancel_button = ttk.Button(
            actions,
            text="Annuler",
            style="Danger.TButton",
            command=self.__cancel_selected_order,
            state="disabled",
        )
        self.__cancel_button.pack(side="right")
        self.__deliver_button = ttk.Button(
            actions,
            text="Confirmer la livraison",
            style="Success.TButton",
            command=self.__confirm_selected_delivery,
            state="disabled",
        )
        self.__deliver_button.pack(side="right", padx=8)
        self.__validate_button = ttk.Button(
            actions,
            text="Valider la commande",
            style="Primary.TButton",
            command=self.__validate_selected_order,
            state="disabled",
        )
        self.__validate_button.pack(side="right")

        frame = tk.Frame(parent, background=COLOR_CARD)
        frame.pack(fill="both", expand=True)
        columns = ("number", "date", "customer", "phone", "items", "total", "status")
        self.__active_tree = ttk.Treeview(frame, columns=columns, show="headings")
        for key, title in (
            ("number", "N° commande"),
            ("date", "Créée le"),
            ("customer", "Client"),
            ("phone", "Téléphone"),
            ("items", "Articles"),
            ("total", "Total"),
            ("status", "État"),
        ):
            self.__active_tree.heading(key, text=title)
        self.__active_tree.column("number", width=120, anchor="center")
        self.__active_tree.column("date", width=125, anchor="center")
        self.__active_tree.column("phone", width=115, anchor="center")
        self.__active_tree.column("items", width=70, anchor="center")
        self.__active_tree.column("total", width=120, anchor="e")
        self.__active_tree.column("status", width=105, anchor="center")
        self.__active_tree.pack(side="left", fill="both", expand=True)
        self.__active_tree.bind(
            "<<TreeviewSelect>>",
            self.__update_active_action_states,
        )
        scrollbar = ttk.Scrollbar(
            frame,
            orient="vertical",
            command=self.__active_tree.yview,
        )
        self.__active_tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")

    def __build_delivery_history(self, parent: tk.Frame) -> None:
        header = tk.Frame(parent, background=COLOR_CARD)
        header.pack(fill="x", pady=(0, 8))
        tk.Label(
            header,
            text="Seules les commandes confirmées LIVRÉES sont affichées ici.",
            background=COLOR_CARD,
            foreground=COLOR_MUTED,
            font=("Segoe UI", 9, "bold"),
        ).pack(side="left")

        frame = tk.Frame(parent, background=COLOR_CARD)
        frame.pack(fill="both", expand=True)
        columns = (
            "number",
            "created",
            "delivered",
            "customer",
            "items",
            "total",
            "status",
        )
        self.__history_tree = ttk.Treeview(frame, columns=columns, show="headings")
        for key, title in (
            ("number", "N° commande"),
            ("created", "Date commande"),
            ("delivered", "Date livraison"),
            ("customer", "Client"),
            ("items", "Articles"),
            ("total", "Total"),
            ("status", "État"),
        ):
            self.__history_tree.heading(key, text=title)
        self.__history_tree.column("number", width=120, anchor="center")
        self.__history_tree.column("created", width=125, anchor="center")
        self.__history_tree.column("delivered", width=125, anchor="center")
        self.__history_tree.column("items", width=70, anchor="center")
        self.__history_tree.column("total", width=120, anchor="e")
        self.__history_tree.column("status", width=90, anchor="center")
        self.__history_tree.pack(side="left", fill="both", expand=True)
        scrollbar = ttk.Scrollbar(
            frame,
            orient="vertical",
            command=self.__history_tree.yview,
        )
        self.__history_tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")

    @staticmethod
    def __parse_non_negative_amount(value: str, label: str) -> float:
        cleaned = value.strip().replace(" ", "").replace(",", ".")
        if cleaned == "":
            return 0.0
        try:
            amount = float(cleaned)
        except ValueError as error:
            raise ValueError(f"{label} doit être un nombre valide.") from error
        if amount < 0:
            raise ValueError(f"{label} ne peut pas être négatif.")
        return amount

    def __add_product(self) -> None:
        selection = self.__product_combo.get()
        if not selection or selection not in self.__product_map:
            messagebox.showwarning(
                "Produit manquant",
                "Sélectionnez un produit à ajouter.",
            )
            return
        try:
            quantity = int(self.__quantity_var.get())
            if quantity <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror(
                "Quantité invalide",
                "La quantité doit être un nombre entier supérieur à zéro.",
            )
            return

        product = self.__product_map[selection]
        existing = next(
            (
                item
                for item in self.__items
                if item["product_id"] == product["product_id"]
            ),
            None,
        )
        current_quantity = int(existing["quantity"]) if existing else 0
        new_quantity = current_quantity + quantity
        if new_quantity > int(product["stock_quantity"]):
            messagebox.showerror(
                "Stock insuffisant",
                f"Le stock disponible pour {product['name']} est de "
                f"{product['stock_quantity']}.",
            )
            return

        if existing:
            existing["quantity"] = new_quantity
        else:
            self.__items.append(
                {
                    "product_id": product["product_id"],
                    "name": product["name"],
                    "unit_price": product["unit_price"],
                    "quantity": quantity,
                }
            )
        self.__quantity_var.set("1")
        self.__refresh_cart()

    def __remove_selected_item(self) -> None:
        selected = self.__cart_tree.selection()
        if not selected:
            messagebox.showwarning(
                "Aucune ligne",
                "Sélectionnez une ligne de commande à retirer.",
            )
            return
        product_id = int(selected[0])
        self.__items = [
            item for item in self.__items if int(item["product_id"]) != product_id
        ]
        self.__refresh_cart()

    def __refresh_cart(self) -> None:
        for row in self.__cart_tree.get_children():
            self.__cart_tree.delete(row)
        for item in self.__items:
            subtotal = float(item["unit_price"]) * int(item["quantity"])
            self.__cart_tree.insert(
                "",
                "end",
                iid=str(item["product_id"]),
                values=(
                    item["name"],
                    format_currency(item["unit_price"]),
                    item["quantity"],
                    format_currency(subtotal),
                ),
            )
        self.__update_total()

    def __update_total(self) -> None:
        try:
            delivery = self.__parse_non_negative_amount(
                self.__delivery_var.get(), "La livraison"
            )
            handling = self.__parse_non_negative_amount(
                self.__handling_var.get(), "La manutention"
            )
            total = self.__order_service.calculate_total(
                self.__items,
                delivery,
                handling,
            )
        except (ValueError, BusinessError):
            self.__total_label.config(text="Total : montant invalide")
        else:
            self.__total_label.config(text=f"Total : {format_currency(total)}")

    def __save_order(self) -> None:
        customer_selection = self.__customer_combo.get()
        if not customer_selection or customer_selection not in self.__customer_map:
            messagebox.showwarning(
                "Client manquant",
                "Sélectionnez le client de la commande.",
            )
            return
        try:
            delivery = self.__parse_non_negative_amount(
                self.__delivery_var.get(), "La livraison"
            )
            handling = self.__parse_non_negative_amount(
                self.__handling_var.get(), "La manutention"
            )
            order_id = self.__order_service.create_order(
                self.__customer_map[customer_selection],
                self.__items,
                delivery,
                handling,
            )
        except ValueError as error:
            messagebox.showerror("Montant invalide", str(error))
        except BusinessError as error:
            messagebox.showerror("Commande non créée", str(error))
        except Exception as error:
            messagebox.showerror("Erreur inattendue", str(error))
        else:
            messagebox.showinfo(
                "Commande créée",
                (
                    f"La commande CMD-{order_id:06d} est EN ATTENTE.\n\n"
                    "Elle se trouve maintenant dans 'Commandes à traiter'. "
                    "Validez-la, puis confirmez sa livraison pour l'envoyer "
                    "dans l'historique."
                ),
            )
            self.__clear_order(ask_confirmation=False)
            self.refresh()
            self.__on_data_changed()

    def __clear_order(self, ask_confirmation: bool = True) -> None:
        if ask_confirmation and self.__items:
            confirmed = messagebox.askyesno(
                "Vider la commande",
                "Retirer tous les produits de la commande en cours ?",
            )
            if not confirmed:
                return
        self.__items.clear()
        self.__delivery_var.set("0")
        self.__handling_var.set("0")
        self.__quantity_var.set("1")
        self.__refresh_cart()

    def __update_active_action_states(self, _event=None) -> None:
        """Active uniquement les actions autorisées pour l'état sélectionné."""
        selected = self.__active_tree.selection()
        if not selected:
            self.__validate_button.configure(state="disabled")
            self.__deliver_button.configure(state="disabled")
            self.__cancel_button.configure(state="disabled")
            return

        values = self.__active_tree.item(selected[0], "values")
        status = str(values[6]).replace("É", "E") if len(values) > 6 else ""
        status = status.upper().replace(" ", "_")

        if status == "EN_ATTENTE":
            self.__validate_button.configure(state="normal")
            self.__deliver_button.configure(state="disabled")
            self.__cancel_button.configure(state="normal")
        elif status == "VALIDEE":
            self.__validate_button.configure(state="disabled")
            self.__deliver_button.configure(state="normal")
            self.__cancel_button.configure(state="normal")
        else:
            self.__validate_button.configure(state="disabled")
            self.__deliver_button.configure(state="disabled")
            self.__cancel_button.configure(state="disabled")

    def __get_selected_active_order(self):
        selected = self.__active_tree.selection()
        if not selected:
            messagebox.showwarning(
                "Aucune commande",
                "Sélectionnez une commande dans l'onglet Commandes à traiter.",
            )
            return None
        return self.__order_service.get_order(int(selected[0]))

    def __validate_selected_order(self) -> None:
        order = self.__get_selected_active_order()
        if order is None:
            return
        confirmed = messagebox.askyesno(
            "Valider la commande",
            (
                f"Valider CMD-{order['id']:06d} pour {order['customer_name']} ?\n\n"
                "Cette étape confirme que la commande est prête à être livrée."
            ),
        )
        if not confirmed:
            return
        try:
            self.__order_service.validate_order(int(order["id"]))
        except BusinessError as error:
            messagebox.showerror("Validation impossible", str(error))
        else:
            messagebox.showinfo(
                "Commande validée",
                "La commande est VALIDÉE. Vous pouvez maintenant confirmer sa livraison.",
            )
            self.refresh()
            self.__on_data_changed()

    def __confirm_selected_delivery(self) -> None:
        order = self.__get_selected_active_order()
        if order is None:
            return
        confirmed = messagebox.askyesno(
            "Confirmer la livraison",
            (
                f"Confirmez-vous que CMD-{order['id']:06d} a réellement été livrée "
                f"au client {order['customer_name']} ?\n\n"
                "Après confirmation, elle quittera les commandes à traiter et "
                "apparaîtra dans l'historique des livraisons."
            ),
        )
        if not confirmed:
            return
        try:
            self.__order_service.confirm_delivery(int(order["id"]))
        except BusinessError as error:
            messagebox.showerror("Livraison non confirmée", str(error))
        else:
            messagebox.showinfo(
                "Livraison confirmée",
                (
                    f"CMD-{order['id']:06d} est maintenant LIVRÉE et a été "
                    "ajoutée à l'historique."
                ),
            )
            self.refresh()
            self.__on_data_changed()

    def __cancel_selected_order(self) -> None:
        order = self.__get_selected_active_order()
        if order is None:
            return
        confirmed = messagebox.askyesno(
            "Annuler la commande",
            (
                f"Annuler CMD-{order['id']:06d} ?\n\n"
                "Les quantités réservées seront remises en stock."
            ),
        )
        if not confirmed:
            return
        try:
            self.__order_service.cancel_order(int(order["id"]))
        except BusinessError as error:
            messagebox.showerror("Annulation impossible", str(error))
        else:
            messagebox.showinfo(
                "Commande annulée",
                "La commande a été annulée et le stock a été restauré.",
            )
            self.refresh()
            self.__on_data_changed()

    def refresh(self) -> None:
        """Recharge les choix, les commandes à traiter et l'historique livré."""
        selected_customer = self.__customer_combo.get()
        selected_product = self.__product_combo.get()

        self.__customer_map.clear()
        customer_values = []
        for customer in self.__customer_service.list_customers():
            label = f"{customer['id']} | {customer['name']} | {customer['phone']}"
            customer_values.append(label)
            self.__customer_map[label] = int(customer["id"])
        self.__customer_combo["values"] = customer_values
        if selected_customer in self.__customer_map:
            self.__customer_combo.set(selected_customer)
        elif customer_values:
            self.__customer_combo.current(0)
        else:
            self.__customer_combo.set("")

        self.__product_map.clear()
        product_values = []
        for product in self.__product_service.list_products():
            label = (
                f"{product['id']} | {product['name']} | "
                f"{format_currency(product['unit_price'])} | "
                f"Stock {product['stock_quantity']}"
            )
            product_values.append(label)
            self.__product_map[label] = {
                "product_id": int(product["id"]),
                "name": product["name"],
                "unit_price": float(product["unit_price"]),
                "stock_quantity": int(product["stock_quantity"]),
            }
        self.__product_combo["values"] = product_values
        if selected_product in self.__product_map:
            self.__product_combo.set(selected_product)
        elif product_values:
            self.__product_combo.current(0)
        else:
            self.__product_combo.set("")

        for row in self.__active_tree.get_children():
            self.__active_tree.delete(row)
        for order in self.__order_service.list_active_orders():
            self.__active_tree.insert(
                "",
                "end",
                iid=str(order["id"]),
                values=(
                    f"CMD-{order['id']:06d}",
                    str(order["order_date"])[:16],
                    order["customer_name"],
                    order["customer_phone"],
                    order["item_count"],
                    format_currency(order["total_amount"]),
                    str(order["status"]).replace("_", " "),
                ),
            )

        self.__active_tree.selection_remove(*self.__active_tree.selection())
        self.__update_active_action_states()

        for row in self.__history_tree.get_children():
            self.__history_tree.delete(row)
        for order in self.__order_service.list_delivered_orders():
            delivered_at = order["delivered_at"] or order["order_date"]
            self.__history_tree.insert(
                "",
                "end",
                iid=str(order["id"]),
                values=(
                    f"CMD-{order['id']:06d}",
                    str(order["order_date"])[:16],
                    str(delivered_at)[:16],
                    order["customer_name"],
                    order["item_count"],
                    format_currency(order["total_amount"]),
                    "LIVRÉE",
                ),
            )
