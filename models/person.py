"""Modèle abstrait représentant une personne."""

from abc import ABC, abstractmethod

from exceptions.business_exceptions import ValidationError


class Person(ABC):
    """Classe abstraite commune aux différents types de personnes."""

    def __init__(self, name: str, phone: str) -> None:
        self.name = name
        self.phone = phone

    @property
    def name(self) -> str:
        """Retourne le nom de la personne."""
        return self.__name

    @name.setter
    def name(self, value: str) -> None:
        value = value.strip()
        if len(value) < 10:
            raise ValidationError("Le nom doit contenir au moins 10 caractères.")
        self.__name = value

    @property
    def phone(self) -> str:
        """Retourne le numéro de téléphone sous forme de texte numérique."""
        return self.__phone

    @phone.setter
    def phone(self, value: str) -> None:
        value = value.strip()
        if not value:
            raise ValidationError("Le numéro de téléphone est obligatoire.")
        if not value.isdigit():
            raise ValidationError(
                "Le numéro de téléphone doit contenir uniquement des chiffres."
            )
        if not 9 <= len(value) <= 10:
            raise ValidationError(
                "Le numéro de téléphone doit contenir entre 9 et 10 chiffres."
            )
        self.__phone = value

    @abstractmethod
    def get_role(self) -> str:
        """Retourne le rôle de la personne."""

    @abstractmethod
    def get_description(self) -> str:
        """Retourne une description de la personne."""
