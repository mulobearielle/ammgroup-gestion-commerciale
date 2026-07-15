"""Modèle abstrait représentant une personne."""

from abc import ABC, abstractmethod

from exceptions.business_exceptions import ValidationError


class Person(ABC):
    """Classe abstraite commune aux clients et aux employés."""

    MIN_NAME_LETTERS = 10

    def __init__(self, name: str, phone: str) -> None:
        """Initialise une personne avec un nom et un téléphone."""
        self.name = name
        self.phone = phone

    @property
    def name(self) -> str:
        """Retourne le nom de la personne."""
        return self.__name

    @name.setter
    def name(self, value: str) -> None:
        """Valide et enregistre le nom."""
        if not isinstance(value, str):
            raise ValidationError(
                "Le nom doit être une chaîne de caractères."
            )

        value = " ".join(value.strip().split())

        if not value:
            raise ValidationError("Le nom ne peut pas être vide.")

        if not all(part.isalpha() for part in value.split()):
            raise ValidationError(
                "Le nom doit contenir uniquement des lettres et des espaces."
            )

        number_of_letters = sum(
            character.isalpha()
            for character in value
        )

        if number_of_letters < self.MIN_NAME_LETTERS:
            raise ValidationError(
                f"Le nom doit contenir au moins "
                f"{self.MIN_NAME_LETTERS} lettres."
            )

        self.__name = value

    @property
    def phone(self) -> str:
        """Retourne le numéro de téléphone."""
        return self.__phone

    @phone.setter
    def phone(self, value: str) -> None:
        """Valide et enregistre le numéro de téléphone.

        Formats acceptés :
        - 0XXXXXXXXX : format local avec 10 chiffres ;
        - 243XXXXXXXXX : format international RDC avec 12 chiffres.
        """
        if not isinstance(value, str):
            raise ValidationError(
                "Le numéro de téléphone doit être une chaîne de caractères."
            )

        value = value.strip()

        if not value:
            raise ValidationError(
                "Le numéro de téléphone est obligatoire."
            )

        if not value.isdigit():
            raise ValidationError(
                "Le numéro de téléphone doit contenir uniquement des chiffres."
            )

        is_local_number = value.startswith("0") and len(value) == 10
        is_country_code_number = value.startswith("243") and len(value) == 12

        if not (is_local_number or is_country_code_number):
            raise ValidationError(
                "Le numéro de téléphone doit commencer par 0 et contenir "
                "10 chiffres, ou commencer par 243 suivi de 9 chiffres."
            )

        self.__phone = value

    @abstractmethod
    def get_role(self) -> str:
        """Retourne le rôle de la personne."""

    @abstractmethod
    def get_description(self) -> str:
        """Retourne une description de la personne."""