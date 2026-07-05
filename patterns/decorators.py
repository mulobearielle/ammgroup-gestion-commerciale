from abc import ABC, abstractmethod

# Ce module implémente le pattern Decorator pour enrichir le coût d'une commande
# avec des frais optionnels (livraison, manutention, etc.) sans modifier la classe de base.

class OrderCost(ABC):
    """Interface commune du pattern Decorator."""

    @abstractmethod
    def calculate_cost(self) -> float:
        """Calcule le coût."""

    @abstractmethod
    def get_details(self) -> str:
        """Décrit les frais appliqués."""


class BaseOrderCost(OrderCost):
    def __init__(self, amount: float) -> None:
        self.amount = amount

    def calculate_cost(self) -> float:
        return self.amount

    def get_details(self) -> str:
        return "Montant de base"


class OrderCostDecorator(OrderCost):
    def __init__(self, order_cost: OrderCost) -> None:
        self.order_cost = order_cost

    def calculate_cost(self) -> float:
        return self.order_cost.calculate_cost()

    def get_details(self) -> str:
        return self.order_cost.get_details()


class DeliveryCostDecorator(OrderCostDecorator):
    def __init__(self, order_cost: OrderCost, delivery_fee: float) -> None:
        super().__init__(order_cost)
        self.delivery_fee = delivery_fee

    def calculate_cost(self) -> float:
        return super().calculate_cost() + self.delivery_fee

    def get_details(self) -> str:
        return f"{super().get_details()} + livraison"


class HandlingCostDecorator(OrderCostDecorator):
    def __init__(self, order_cost: OrderCost, handling_fee: float) -> None:
        super().__init__(order_cost)
        self.handling_fee = handling_fee

    def calculate_cost(self) -> float:
        return super().calculate_cost() + self.handling_fee

    def get_details(self) -> str:
        return f"{super().get_details()} + manutention"
