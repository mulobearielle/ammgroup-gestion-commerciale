from database.database_manager import DatabaseManager
from ui.main_window import MainWindow


def main() -> None:
    """Initialise la base de données et démarre l'application."""
    database = DatabaseManager()
    database.create_tables()
    MainWindow(database).run()


if __name__ == "__main__":
    main()
