"""Exceptions métier personnalisées de l'application."""


class BusinessError(Exception):
    """Classe de base de toutes les erreurs métier."""


class ValidationError(BusinessError):
    """Levée lorsqu'une donnée fournie est invalide."""


class DuplicateCustomerError(BusinessError):
    """Levée lorsqu'un numéro de client existe déjà."""


class DuplicateProductError(BusinessError):
    """Levée lorsqu'un produit portant le même nom existe déjà."""


class StockInsufficientError(BusinessError):
    """Levée lorsque le stock disponible est insuffisant."""


class CustomerNotFoundError(BusinessError):
    """Levée lorsqu'un client sélectionné est introuvable."""


class ProductNotFoundError(BusinessError):
    """Levée lorsqu'un produit sélectionné est introuvable."""


class EmptyOrderError(BusinessError):
    """Levée lorsqu'une commande ne contient aucun produit."""
