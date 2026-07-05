"""Services métier liés aux clients."""

import sqlite3

from database.database_manager import DatabaseManager
from exceptions.business_exceptions import DuplicateCustomerError
from models.customer import Customer


class CustomerService:
    """Fournit les opérations de gestion des clients."""

    def __init__(self, database: DatabaseManager) -> None:
        self.__database = database

    def create_customer(self, name: str, phone: str, address: str) -> int:
        """Valide puis enregistre un nouveau client."""
        customer = Customer(name, phone, address)
        try:
            return self.__database.execute(
                "INSERT INTO customers(name, phone, address) VALUES (?, ?, ?)",
                (customer.name, customer.phone, customer.address),
            )
        except sqlite3.IntegrityError as error:
            raise DuplicateCustomerError(
                "Un client utilise déjà ce numéro de téléphone."
            ) from error

    def list_customers(self) -> list:
        """Retourne les clients du plus récent au plus ancien."""
        return self.__database.fetch_all(
            "SELECT id, name, phone, address FROM customers ORDER BY id DESC"
        )

    def count_customers(self) -> int:
        """Retourne le nombre total de clients."""
        row = self.__database.fetch_one("SELECT COUNT(*) AS total FROM customers")
        return int(row["total"]) if row else 0
