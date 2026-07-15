"""Services métier liés aux clients."""

import sqlite3

from database.database_manager import DatabaseManager
from exceptions.business_exceptions import (
    DuplicateCustomerError,
    ValidationError,
)
from models.customer import Customer


class CustomerService:
    """Fournit les opérations de gestion des clients."""

    def __init__(self, database: DatabaseManager) -> None:
        """Initialise le service avec la base de données."""
        self.__database = database

    def create_customer(
        self,
        name: str,
        phone: str,
        address: str,
    ) -> int:
        """Valide puis enregistre un nouveau client."""
        customer = Customer(name, phone, address)

        try:
            return self.__database.execute(
                """
                INSERT INTO customers(name, phone, address)
                VALUES (?, ?, ?)
                """,
                (
                    customer.name,
                    customer.phone,
                    customer.address,
                ),
            )
        except sqlite3.IntegrityError as error:
            raise DuplicateCustomerError(
                "Un client utilise déjà ce numéro de téléphone."
            ) from error

    def update_customer(
        self,
        customer_id: int,
        name: str,
        phone: str,
        address: str,
    ) -> None:
        """Modifie les informations d'un client existant."""
        customer = Customer(name, phone, address)

        try:
            self.__database.execute(
                """
                UPDATE customers
                SET name = ?, phone = ?, address = ?
                WHERE id = ?
                """,
                (
                    customer.name,
                    customer.phone,
                    customer.address,
                    customer_id,
                ),
            )
        except sqlite3.IntegrityError as error:
            raise DuplicateCustomerError(
                "Un autre client utilise déjà ce numéro de téléphone."
            ) from error

    def delete_customer(self, customer_id: int) -> None:
        """Supprime un client uniquement s'il n'a aucune commande."""
        row = self.__database.fetch_one(
            """
            SELECT COUNT(*) AS total
            FROM orders
            WHERE customer_id = ?
            """,
            (customer_id,),
        )

        if row and int(row["total"]) > 0:
            raise ValidationError(
                "Ce client possède déjà des commandes. "
                "Il ne peut pas être supprimé."
            )

        self.__database.execute(
            "DELETE FROM customers WHERE id = ?",
            (customer_id,),
        )

    def list_customers(self) -> list:
        """Retourne les clients du plus récent au plus ancien."""
        return self.__database.fetch_all(
            """
            SELECT id, name, phone, address
            FROM customers
            ORDER BY id DESC
            """
        )

    def count_customers(self) -> int:
        """Retourne le nombre total de clients."""
        row = self.__database.fetch_one(
            "SELECT COUNT(*) AS total FROM customers"
        )

        return int(row["total"]) if row else 0