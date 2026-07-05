"""Tests unitaires des principales règles métier."""

# Ce fichier contient des tests d'intégration légers pour vérifier les règles
# métier essentielles: validation des clients, gestion du stock, calcul des totaux
# et cycle de livraison des commandes.

import tempfile  # Permet de créer un répertoire temporaire pour isoler la base de données.
import unittest  # Framework standard de tests unitaires en Python.
from pathlib import Path  # Utilisé pour construire des chemins de fichiers de manière portable.

from database.database_manager import DatabaseManager  # Gestionnaire de base de données SQLite.
from exceptions.business_exceptions import StockInsufficientError, ValidationError  # Exceptions métier.
from models.customer import Customer  # Modèle client.
from services.customer_service import CustomerService  # Service de gestion des clients.
from services.order_service import OrderService  # Service de gestion des commandes.
from services.product_service import ProductService  # Service de gestion des produits.


class BusinessRulesTest(unittest.TestCase):
    """Vérifie le téléphone, les totaux, le stock et le cycle de livraison."""

    def setUp(self) -> None:
        self.temp_directory = tempfile.TemporaryDirectory()  # Crée un dossier temporaire pour les tests.
        database_path = str(Path(self.temp_directory.name) / "test.db")  # Chemin de la base de données de test.
        self.database = DatabaseManager(database_path)  # Initialise le gestionnaire de base de données.
        self.database.create_tables()  # Crée les tables SQLite nécessaires.
        self.customers = CustomerService(self.database)  # Initialise le service client.
        self.products = ProductService(self.database)  # Initialise le service produit.
        self.orders = OrderService(self.database)  # Initialise le service commande.

    def tearDown(self) -> None:
        self.temp_directory.cleanup()  # Supprime le dossier temporaire après chaque test.

    def create_sample_order(self) -> tuple[int, int]:
        customer_id = self.customers.create_customer(
            "Client Test", "0991234567", "Lubumbashi"
        )  # Crée un client de test.
        product_id = self.products.create_product("Gros sac", 25000, 10)  # Crée un produit de test.
        order_id = self.orders.create_order(
            customer_id,
            [
                {
                    "product_id": product_id,
                    "name": "Gros sac",
                    "unit_price": 25000,
                    "quantity": 2,
                }
            ],
            5000,
            2000,
        )  # Crée une commande avec frais de livraison et manutention.
        return order_id, product_id  # Retourne l'ID de la commande et du produit.

    def test_phone_accepts_digits_only(self) -> None:
        with self.assertRaises(ValidationError):
            Customer("Client Test", "099A12345", "Lubumbashi")  # Doit lever une erreur si le téléphone contient une lettre.

    def test_order_calculation_and_stock_update(self) -> None:
        order_id, _ = self.create_sample_order()  # Crée une commande de test.
        self.assertEqual(order_id, 1)  # Vérifie que l'ID de la commande commence à 1.
        self.assertEqual(self.orders.list_orders()[0]["total_amount"], 57000)  # Vérifie le montant total calculé.
        self.assertEqual(self.products.list_products()[0]["stock_quantity"], 8)  # Vérifie la diminution du stock.
        self.assertEqual(len(self.orders.list_active_orders()), 1)  # Vérifie qu'il y a une commande active.
        self.assertEqual(len(self.orders.list_delivered_orders()), 0)  # Vérifie qu'aucune commande n'est encore livrée.

    def test_delivery_requires_validation(self) -> None:
        order_id, _ = self.create_sample_order()  # Crée une commande de test.
        with self.assertRaises(ValidationError):
            self.orders.confirm_delivery(order_id)  # Ne doit pas confirmer la livraison avant validation.

    def test_delivered_order_moves_to_history(self) -> None:
        order_id, _ = self.create_sample_order()  # Crée une commande de test.
        self.orders.validate_order(order_id)  # Valide la commande.
        self.assertEqual(self.orders.list_active_orders()[0]["status"], "VALIDEE")  # Vérifie le statut validé.

        self.orders.confirm_delivery(order_id)  # Confirme la livraison.

        self.assertEqual(len(self.orders.list_active_orders()), 0)  # Aucune commande active après livraison.
        delivered = self.orders.list_delivered_orders()  # Récupère les commandes livrées.
        self.assertEqual(len(delivered), 1)  # Vérifie qu'une commande est livrée.
        self.assertEqual(delivered[0]["status"], "LIVREE")  # Vérifie le statut de livraison.
        self.assertIsNotNone(delivered[0]["delivered_at"])  # Vérifie la date de livraison.
        self.assertEqual(self.orders.total_revenue(), 57000)  # Vérifie le chiffre d'affaires total.

    def test_insufficient_stock_is_rejected(self) -> None:
        customer_id = self.customers.create_customer(
            "Client Test", "0991234567", "Lubumbashi"
        )  # Crée un client de test.
        product_id = self.products.create_product("Petit sac", 9000, 2)  # Crée un produit avec stock limité.
        with self.assertRaises(StockInsufficientError):
            self.orders.create_order(
                customer_id,
                [
                    {
                        "product_id": product_id,
                        "name": "Petit sac",
                        "unit_price": 9000,
                        "quantity": 5,
                    }
                ],
            )  # Doit lever une erreur si la quantité demandée dépasse le stock.

    def test_cancellation_restores_stock(self) -> None:
        order_id, _ = self.create_sample_order()  # Crée une commande de test.
        self.orders.cancel_order(order_id)  # Annule la commande.
        self.assertEqual(self.products.list_products()[0]["stock_quantity"], 10)  # Vérifie que le stock est restauré.
        self.assertEqual(len(self.orders.list_active_orders()), 0)  # Vérifie qu'il n'y a plus de commande active.
        self.assertEqual(len(self.orders.list_delivered_orders()), 0)  # Vérifie qu'il n'y a pas de commande livrée.

    def test_delivered_order_cannot_be_cancelled(self) -> None:
        order_id, _ = self.create_sample_order()  # Crée une commande de test.
        self.orders.validate_order(order_id)  # Valide la commande.
        self.orders.confirm_delivery(order_id)  # Confirme la livraison.
        with self.assertRaises(ValidationError):
            self.orders.cancel_order(order_id)  # Doit lever une erreur si on annule une commande livrée.


if __name__ == "__main__":
    unittest.main()  # Exécute les tests si le module est lancé directement.
