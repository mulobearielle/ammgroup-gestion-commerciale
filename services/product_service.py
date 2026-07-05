"""Services métier liés aux produits et au stock."""

import sqlite3

from database.database_manager import DatabaseManager
from exceptions.business_exceptions import DuplicateProductError, ValidationError
from models.product import Product


class ProductService:
    """Fournit les opérations de gestion des produits."""

    def __init__(self, database: DatabaseManager) -> None:
        self.__database = database

    def create_product(self, name: str, unit_price: float, stock: int) -> int:
        """Crée un produit avec un stock initial."""
        product = Product(name, unit_price, stock)
        try:
            return self.__database.execute(
                """
                INSERT INTO products(name, unit_price, stock_quantity)
                VALUES (?, ?, ?)
                """,
                (product.name, product.unit_price, product.stock_quantity),
            )
        except sqlite3.IntegrityError as error:
            raise DuplicateProductError(
                "Un produit portant ce nom existe déjà."
            ) from error

    def restock_product(self, product_id: int, quantity: int) -> None:
        """Ajoute une quantité positive au stock d'un produit."""
        if quantity <= 0:
            raise ValidationError(
                "La quantité de réapprovisionnement doit être supérieure à zéro."
            )
        self.__database.execute(
            """
            UPDATE products
            SET stock_quantity = stock_quantity + ?
            WHERE id = ?
            """,
            (quantity, product_id),
        )

    def list_products(self) -> list:
        """Retourne tous les produits."""
        return self.__database.fetch_all(
            """
            SELECT id, name, unit_price, stock_quantity
            FROM products ORDER BY id DESC
            """
        )

    def count_products(self) -> int:
        """Retourne le nombre de produits."""
        row = self.__database.fetch_one("SELECT COUNT(*) AS total FROM products")
        return int(row["total"]) if row else 0

    def total_stock(self) -> int:
        """Retourne la somme des quantités en stock."""
        row = self.__database.fetch_one(
            "SELECT COALESCE(SUM(stock_quantity), 0) AS total FROM products"
        )
        return int(row["total"]) if row else 0

    def count_low_stock(self, threshold: int = 10) -> int:
        """Compte les produits dont le stock est faible."""
        row = self.__database.fetch_one(
            "SELECT COUNT(*) AS total FROM products WHERE stock_quantity <= ?",
            (threshold,),
        )
        return int(row["total"]) if row else 0
