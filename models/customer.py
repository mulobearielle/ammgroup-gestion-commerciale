from models.person import Person  # Importe la classe Person de laquelle hériter.

# Ce module définit le modèle Client, qui étend Person avec des informations
# spécifiques aux clients de l'entreprise.

class Customer(Person):  # Déclare une classe Customer héritant de Person.
    """Client de l'entreprise."""  # Docstring décrivant la classe Customer.

    def __init__(self, name: str, phone: str, address: str = "") -> None:  # Constructeur du client.
        super().__init__(name, phone)  # Initialise les attributs de base via la classe parente.
        self.__address = address.strip()  # Stocke l'adresse du client après suppression des espaces.

    @property  # Indique que la méthode suivante est un getter.
    def address(self) -> str:  # Getter pour l'attribut adresse.
        return self.__address  # Retourne l'adresse privée du client.

    @address.setter  # Indique que la méthode suivante est le setter pour address.
    def address(self, value: str) -> None:  # Setter pour mettre à jour l'adresse du client.
        self.__address = value.strip()  # Stocke l'adresse après suppression des espaces.

    def get_role(self) -> str:  # Méthode retournant le rôle du modèle.
        return "Client"  # Retourne la chaîne représentant le rôle.

    def get_description(self) -> str:  # Méthode retournant la description du client.
        return f"Client : {self.name} - {self.phone}"  # Retourne une description incluant le nom et le téléphone.
