"""Services métier liés à la création et au suivi des commandes."""

# Ce module gère la création, la validation, la livraison et l'annulation
# des commandes, ainsi que le calcul des montants et la gestion du stock associé.

from database.database_manager import DatabaseManager
from exceptions.business_exceptions import (
    CustomerNotFoundError,
    EmptyOrderError,
    ProductNotFoundError,
    StockInsufficientError,
    ValidationError,
)
from patterns.composite import OrderGroup, SimpleOrderItem
from patterns.decorators import (
    BaseOrderCost,
    DeliveryCostDecorator,
    HandlingCostDecorator,
)


class OrderService:
    """Crée les commandes et contrôle leur cycle de livraison."""

    STATUS_PENDING = "EN_ATTENTE"
    STATUS_VALIDATED = "VALIDEE"
    STATUS_DELIVERED = "LIVREE"
    STATUS_CANCELLED = "ANNULEE"

    VALID_STATUSES = {
        STATUS_PENDING,
        STATUS_VALIDATED,
        STATUS_DELIVERED,
        STATUS_CANCELLED,
    }

    def __init__(self, database: DatabaseManager) -> None:
        self.__database = database

    def calculate_total(
        self,
        items: list[dict],
        delivery_fee: float = 0,
        handling_fee: float = 0,
    ) -> float:
        """Calcule le total grâce aux patterns Composite et Decorator."""
        if not items:
            return 0.0
        if delivery_fee < 0 or handling_fee < 0:
            raise ValidationError("Les frais ne peuvent pas être négatifs.")

        group = OrderGroup("Commande AMMGROUP")
        for item in items:
            group.add(
                SimpleOrderItem(
                    item["name"],
                    float(item["unit_price"]),
                    int(item["quantity"]),
                )
            )

        cost = BaseOrderCost(group.calculate_total())
        if delivery_fee > 0:
            cost = DeliveryCostDecorator(cost, delivery_fee)
        if handling_fee > 0:
            cost = HandlingCostDecorator(cost, handling_fee)
        return float(cost.calculate_cost())

    def create_order(
        self,
        customer_id: int,
        items: list[dict],
        delivery_fee: float = 0,
        handling_fee: float = 0,
    ) -> int:
        """Crée une commande EN_ATTENTE et réserve immédiatement le stock."""
        if not items:
            raise EmptyOrderError("Ajoutez au moins un produit à la commande.")
        if delivery_fee < 0 or handling_fee < 0:
            raise ValidationError("Les frais ne peuvent pas être négatifs.")

        connection = self.__database.connect()
        try:
            connection.execute("BEGIN IMMEDIATE")

            customer = connection.execute(
                "SELECT id FROM customers WHERE id = ?",
                (customer_id,),
            ).fetchone()
            if customer is None:
                raise CustomerNotFoundError("Le client sélectionné est introuvable.")

            requested_by_product: dict[int, int] = {}
            for item in items:
                product_id = int(item["product_id"])
                quantity = int(item["quantity"])
                if quantity <= 0:
                    raise ValidationError(
                        "Chaque quantité doit être supérieure à zéro."
                    )
                requested_by_product[product_id] = (
                    requested_by_product.get(product_id, 0) + quantity
                )

            validated_items: list[dict] = []
            for product_id, quantity in requested_by_product.items():
                product = connection.execute(
                    """
                    SELECT id, name, unit_price, stock_quantity
                    FROM products
                    WHERE id = ?
                    """,
                    (product_id,),
                ).fetchone()
                if product is None:
                    raise ProductNotFoundError(
                        f"Le produit d'identifiant {product_id} est introuvable."
                    )
                if int(product["stock_quantity"]) < quantity:
                    raise StockInsufficientError(
                        f"Stock insuffisant pour {product['name']} : "
                        f"{product['stock_quantity']} disponible(s), "
                        f"{quantity} demandé(s)."
                    )
                validated_items.append(
                    {
                        "product_id": product_id,
                        "name": product["name"],
                        "unit_price": float(product["unit_price"]),
                        "quantity": quantity,
                    }
                )

            total = self.calculate_total(
                validated_items,
                float(delivery_fee),
                float(handling_fee),
            )
            cursor = connection.execute(
                """
                INSERT INTO orders(
                    customer_id, status, total_amount,
                    delivery_fee, handling_fee
                )
                VALUES (?, 'EN_ATTENTE', ?, ?, ?)
                """,
                (customer_id, total, delivery_fee, handling_fee),
            )
            order_id = int(cursor.lastrowid)

            for item in validated_items:
                connection.execute(
                    """
                    INSERT INTO order_items(
                        order_id, product_id, quantity, unit_price
                    ) VALUES (?, ?, ?, ?)
                    """,
                    (
                        order_id,
                        item["product_id"],
                        item["quantity"],
                        item["unit_price"],
                    ),
                )
                connection.execute(
                    """
                    UPDATE products
                    SET stock_quantity = stock_quantity - ?
                    WHERE id = ?
                    """,
                    (item["quantity"], item["product_id"]),
                )

            connection.commit()
            return order_id
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    @staticmethod
    def __base_order_query() -> str:
        return """
            SELECT
                o.id,
                o.order_date,
                o.validated_at,
                o.delivered_at,
                o.status,
                o.total_amount,
                o.delivery_fee,
                o.handling_fee,
                c.name AS customer_name,
                c.phone AS customer_phone,
                COALESCE(SUM(oi.quantity), 0) AS item_count
            FROM orders o
            JOIN customers c ON c.id = o.customer_id
            LEFT JOIN order_items oi ON oi.order_id = o.id
        """

    def list_orders(self, limit: int | None = None) -> list:
        """Retourne toutes les commandes, principalement pour la compatibilité."""
        query = self.__base_order_query() + """
            GROUP BY o.id
            ORDER BY o.id DESC
        """
        parameters: tuple = ()
        if limit is not None:
            query += " LIMIT ?"
            parameters = (limit,)
        return self.__database.fetch_all(query, parameters)

    def list_active_orders(self) -> list:
        """Retourne uniquement les commandes encore à traiter."""
        query = self.__base_order_query() + """
            WHERE o.status IN ('EN_ATTENTE', 'VALIDEE')
            GROUP BY o.id
            ORDER BY o.id DESC
        """
        return self.__database.fetch_all(query)

    def list_delivered_orders(self, limit: int | None = None) -> list:
        """Retourne l'historique, exclusivement composé des commandes livrées."""
        query = self.__base_order_query() + """
            WHERE o.status = 'LIVREE'
            GROUP BY o.id
            ORDER BY COALESCE(o.delivered_at, o.order_date) DESC, o.id DESC
        """
        parameters: tuple = ()
        if limit is not None:
            query += " LIMIT ?"
            parameters = (limit,)
        return self.__database.fetch_all(query, parameters)

    def get_order(self, order_id: int):
        """Retourne une commande avec le client, ou None si elle n'existe pas."""
        query = self.__base_order_query() + """
            WHERE o.id = ?
            GROUP BY o.id
        """
        rows = self.__database.fetch_all(query, (order_id,))
        return rows[0] if rows else None

    def validate_order(self, order_id: int) -> None:
        """Passe une commande EN_ATTENTE à VALIDEE."""
        connection = self.__database.connect()
        try:
            connection.execute("BEGIN IMMEDIATE")
            order = connection.execute(
                "SELECT status FROM orders WHERE id = ?",
                (order_id,),
            ).fetchone()
            if order is None:
                raise ValidationError("La commande sélectionnée est introuvable.")
            if order["status"] != self.STATUS_PENDING:
                raise ValidationError(
                    "Seule une commande EN ATTENTE peut être validée."
                )
            connection.execute(
                """
                UPDATE orders
                SET status = 'VALIDEE', validated_at = CURRENT_TIMESTAMP
                WHERE id = ?
                """,
                (order_id,),
            )
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def confirm_delivery(self, order_id: int) -> None:
        """Confirme la livraison et déplace logiquement la commande vers l'historique."""
        connection = self.__database.connect()
        try:
            connection.execute("BEGIN IMMEDIATE")
            order = connection.execute(
                "SELECT status FROM orders WHERE id = ?",
                (order_id,),
            ).fetchone()
            if order is None:
                raise ValidationError("La commande sélectionnée est introuvable.")
            if order["status"] != self.STATUS_VALIDATED:
                raise ValidationError(
                    "La commande doit d'abord être VALIDÉE avant de confirmer sa livraison."
                )
            connection.execute(
                """
                UPDATE orders
                SET status = 'LIVREE', delivered_at = CURRENT_TIMESTAMP
                WHERE id = ?
                """,
                (order_id,),
            )
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def cancel_order(self, order_id: int) -> None:
        """Annule une commande non livrée et remet ses articles en stock."""
        connection = self.__database.connect()
        try:
            connection.execute("BEGIN IMMEDIATE")
            order = connection.execute(
                "SELECT status FROM orders WHERE id = ?",
                (order_id,),
            ).fetchone()
            if order is None:
                raise ValidationError("La commande sélectionnée est introuvable.")
            if order["status"] == self.STATUS_DELIVERED:
                raise ValidationError("Une commande déjà livrée ne peut pas être annulée.")
            if order["status"] == self.STATUS_CANCELLED:
                raise ValidationError("Cette commande est déjà annulée.")

            items = connection.execute(
                """
                SELECT product_id, quantity
                FROM order_items
                WHERE order_id = ?
                """,
                (order_id,),
            ).fetchall()
            for item in items:
                connection.execute(
                    """
                    UPDATE products
                    SET stock_quantity = stock_quantity + ?
                    WHERE id = ?
                    """,
                    (item["quantity"], item["product_id"]),
                )
            connection.execute(
                "UPDATE orders SET status = 'ANNULEE' WHERE id = ?",
                (order_id,),
            )
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def update_status(self, order_id: int, status: str) -> None:
        """Compatibilité : applique les transitions métier autorisées."""
        if status == self.STATUS_VALIDATED:
            self.validate_order(order_id)
        elif status == self.STATUS_DELIVERED:
            self.confirm_delivery(order_id)
        elif status == self.STATUS_CANCELLED:
            self.cancel_order(order_id)
        else:
            raise ValidationError(
                "Le retour manuel au statut EN_ATTENTE n'est pas autorisé."
            )

    def count_orders(self) -> int:
        """Retourne le nombre total de commandes enregistrées."""
        row = self.__database.fetch_one("SELECT COUNT(*) AS total FROM orders")
        return int(row["total"]) if row else 0

    def count_pending_orders(self) -> int:
        """Compte toutes les commandes qui ne sont pas encore livrées ou annulées."""
        row = self.__database.fetch_one(
            """
            SELECT COUNT(*) AS total
            FROM orders
            WHERE status IN ('EN_ATTENTE', 'VALIDEE')
            """
        )
        return int(row["total"]) if row else 0

    def count_delivered_orders(self) -> int:
        """Compte les commandes présentes dans l'historique de livraison."""
        row = self.__database.fetch_one(
            "SELECT COUNT(*) AS total FROM orders WHERE status = 'LIVREE'"
        )
        return int(row["total"]) if row else 0

    def total_revenue(self) -> float:
        """Retourne le chiffre d'affaires réellement livré."""
        row = self.__database.fetch_one(
            """
            SELECT COALESCE(SUM(total_amount), 0) AS total
            FROM orders
            WHERE status = 'LIVREE'
            """
        )
        return float(row["total"]) if row else 0.0
