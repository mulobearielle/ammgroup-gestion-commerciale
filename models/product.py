from exceptions.business_exceptions import ValidationError

# Ce module définit le modèle Produit avec sa validation métier, son prix
# unitaire et sa gestion de stock.

class Product:
    """Produit commercialisé par AMMGROUP."""

    def __init__(self, name: str, unit_price: float, stock_quantity: int = 0) -> None:
        self.name = name
        self.unit_price = unit_price
        self.stock_quantity = stock_quantity

    @property
    def name(self) -> str:
        return self.__name

    @name.setter
    def name(self, value: str) -> None:
        value = value.strip()
        if len(value) < 2:
            raise ValidationError("Le nom du produit est trop court.")
        self.__name = value

    @property
    def unit_price(self) -> float:
        return self.__unit_price

    @unit_price.setter
    def unit_price(self, value: float) -> None:
        if value <= 0:
            raise ValidationError("Le prix doit être supérieur à zéro.")
        self.__unit_price = float(value)

    @property
    def stock_quantity(self) -> int:
        return self.__stock_quantity

    @stock_quantity.setter
    def stock_quantity(self, value: int) -> None:
        if value < 0:
            raise ValidationError("Le stock ne peut pas être négatif.")
        self.__stock_quantity = int(value)

    def calculate_amount(self, quantity: int) -> float:
        if quantity <= 0:
            raise ValidationError("La quantité doit être supérieure à zéro.")
        return self.__unit_price * quantity
