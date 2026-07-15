"""Modèle représentant un client."""

from models.person import Person


class Customer(Person):
    """Client de l'entreprise AMMGROUP."""

    def __init__(
        self,
        name: str,
        phone: str,
        address: str = "",
    ) -> None:
        """Initialise un client."""
        super().__init__(name, phone)
        self.address = address

    @property
    def address(self) -> str:
        """Retourne l'adresse du client."""
        return self.__address

    @address.setter
    def address(self, value: str) -> None:
        """Valide et enregistre l'adresse du client."""
        if not isinstance(value, str):
            value = ""

        self.__address = value.strip()

    def get_role(self) -> str:
        """Retourne le rôle du client."""
        return "Client"

    def get_description(self) -> str:
        """Retourne une description du client."""
        return f"{self.get_role()} : {self.name} - {self.phone}"