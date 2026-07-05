from exceptions.business_exceptions import ValidationError
from models.employee import Employee


class SalesAgent(Employee):
    """Troisième niveau : Person -> Employee -> SalesAgent."""

    def __init__(
        self,
        name: str,
        phone: str,
        employee_number: str,
        commission_rate: float,
    ) -> None:
        super().__init__(name, phone, employee_number)
        self.commission_rate = commission_rate

    @property
    def commission_rate(self) -> float:
        return self.__commission_rate

    @commission_rate.setter
    def commission_rate(self, value: float) -> None:
        if not 0 <= value <= 1:
            raise ValidationError("Le taux doit être compris entre 0 et 1.")
        self.__commission_rate = value

    def get_role(self) -> str:
        return "Agent commercial"

    def calculate_commission(self, amount: float) -> float:
        if amount < 0:
            raise ValidationError("Le montant ne peut pas être négatif.")
        return amount * self.__commission_rate
