from exceptions.business_exceptions import ValidationError
from models.person import Person

# Ce module définit le modèle Employé, qui étend Person avec un matricule
# et les règles de validation spécifiques au personnel.

class Employee(Person):
    """Deuxième niveau de la hiérarchie d'héritage."""

    def __init__(self, name: str, phone: str, employee_number: str) -> None:
        super().__init__(name, phone)
        self.employee_number = employee_number

    @property
    def employee_number(self) -> str:
        return self.__employee_number

    @employee_number.setter
    def employee_number(self, value: str) -> None:
        value = value.strip()
        if not value:
            raise ValidationError("Le matricule est obligatoire.")
        self.__employee_number = value

    def get_role(self) -> str:
        return "Employé"

    def get_description(self) -> str:
        return f"{self.get_role()} : {self.name}"
