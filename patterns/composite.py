from abc import ABC, abstractmethod

# Ce module implémente le pattern Composite pour assembler des éléments de commande
# simples et des groupes de commandes dans une structure arborescente.

class OrderComponent(ABC):
    """Composant commun du pattern Composite."""

    @abstractmethod
    def calculate_total(self) -> float:
        """Calcule le total du composant."""

    @abstractmethod
    def get_label(self) -> str:
        """Retourne le libellé du composant."""


class SimpleOrderItem(OrderComponent):
    def __init__(self, label: str, unit_price: float, quantity: int) -> None:
        self.label = label
        self.unit_price = unit_price
        self.quantity = quantity

    def calculate_total(self) -> float:
        return self.unit_price * self.quantity

    def get_label(self) -> str:
        return self.label


class OrderGroup(OrderComponent):
    def __init__(self, label: str) -> None:
        self.label = label
        self.__components: list[OrderComponent] = []

    def add(self, component: OrderComponent) -> None:
        self.__components.append(component)

    def remove(self, component: OrderComponent) -> None:
        self.__components.remove(component)

    def calculate_total(self) -> float:
        return sum(item.calculate_total() for item in self.__components)

    def get_label(self) -> str:
        return self.label

    def __iter__(self):
        return iter(self.__components)
