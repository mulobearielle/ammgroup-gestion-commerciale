"""Gestion de la base de données SQLite."""

# Ce module fournit un gestionnaire de base de données SQLite pour l'application,
# en encapsulant la connexion, la création des tables, et les opérations SQL courantes.

import sqlite3
from pathlib import Path
from typing import Any

from config import DATABASE_PATH


class DatabaseManager:
    """Centralise la connexion SQLite et les requêtes communes."""

    def __init__(self, database_path: str = DATABASE_PATH) -> None:
        self.__database_path = database_path
        Path(database_path).parent.mkdir(parents=True, exist_ok=True)

    @property
    def database_path(self) -> str:
        """Retourne le chemin de la base de données."""
        return self.__database_path

    def connect(self) -> sqlite3.Connection:
        """Ouvre une connexion SQLite avec les clés étrangères actives."""
        connection = sqlite3.connect(self.__database_path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def create_tables(self) -> None:
        """Crée les tables et applique les migrations simples."""
        connection = self.connect()
        try:
            connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS customers (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    phone TEXT NOT NULL UNIQUE,
                    address TEXT
                );

                CREATE TABLE IF NOT EXISTS products (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL UNIQUE,
                    unit_price REAL NOT NULL CHECK(unit_price > 0),
                    stock_quantity INTEGER NOT NULL DEFAULT 0
                        CHECK(stock_quantity >= 0)
                );

                CREATE TABLE IF NOT EXISTS orders (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    customer_id INTEGER NOT NULL,
                    order_date TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    status TEXT NOT NULL DEFAULT 'EN_ATTENTE',
                    total_amount REAL NOT NULL DEFAULT 0,
                    delivery_fee REAL NOT NULL DEFAULT 0,
                    handling_fee REAL NOT NULL DEFAULT 0,
                    validated_at TEXT,
                    delivered_at TEXT,
                    FOREIGN KEY(customer_id) REFERENCES customers(id)
                );

                CREATE TABLE IF NOT EXISTS order_items (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    order_id INTEGER NOT NULL,
                    product_id INTEGER NOT NULL,
                    quantity INTEGER NOT NULL CHECK(quantity > 0),
                    unit_price REAL NOT NULL CHECK(unit_price > 0),
                    FOREIGN KEY(order_id) REFERENCES orders(id),
                    FOREIGN KEY(product_id) REFERENCES products(id)
                );
                """
            )
            self.__ensure_column(
                connection, "orders", "delivery_fee", "REAL NOT NULL DEFAULT 0"
            )
            self.__ensure_column(
                connection, "orders", "handling_fee", "REAL NOT NULL DEFAULT 0"
            )
            self.__ensure_column(
                connection, "orders", "validated_at", "TEXT"
            )
            self.__ensure_column(
                connection, "orders", "delivered_at", "TEXT"
            )
            connection.commit()
        finally:
            connection.close()

    @staticmethod
    def __ensure_column(
        connection: sqlite3.Connection,
        table_name: str,
        column_name: str,
        definition: str,
    ) -> None:
        columns = {
            row["name"]
            for row in connection.execute(f"PRAGMA table_info({table_name})")
        }
        if column_name not in columns:
            connection.execute(
                f"ALTER TABLE {table_name} ADD COLUMN {column_name} {definition}"
            )

    def fetch_one(
        self,
        query: str,
        parameters: tuple[Any, ...] = (),
    ) -> sqlite3.Row | None:
        """Exécute une requête SELECT et retourne une ligne."""
        connection = self.connect()
        try:
            return connection.execute(query, parameters).fetchone()
        finally:
            connection.close()

    def fetch_all(
        self,
        query: str,
        parameters: tuple[Any, ...] = (),
    ) -> list[sqlite3.Row]:
        """Exécute une requête SELECT et retourne toutes les lignes."""
        connection = self.connect()
        try:
            return connection.execute(query, parameters).fetchall()
        finally:
            connection.close()

    def execute(self, query: str, parameters: tuple[Any, ...] = ()) -> int:
        """Exécute une requête d'écriture et retourne l'identifiant créé."""
        connection = self.connect()
        try:
            cursor = connection.execute(query, parameters)
            connection.commit()
            return int(cursor.lastrowid)
        finally:
            connection.close()
