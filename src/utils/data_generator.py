"""Mock data generation utilities."""

import random
import uuid
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional


class MockDataGenerator:
    """Utility class for generating mock data."""

    @staticmethod
    def generate_id() -> str:
        """Generate a unique identifier."""
        return str(uuid.uuid4())

    @staticmethod
    def random_date(start_date: Optional[datetime] = None, end_date: Optional[datetime] = None) -> datetime:
        """
        Generate a random date within a range.

        Args:
            start_date: Start of date range (default: 1 year ago)
            end_date: End of date range (default: now)

        Returns:
            Random datetime
        """
        if not end_date:
            end_date = datetime.now()
        if not start_date:
            start_date = end_date - timedelta(days=365)

        delta = end_date - start_date
        random_days = random.randint(0, delta.days)
        return start_date + timedelta(days=random_days)

    @staticmethod
    def random_percentage() -> float:
        """Generate a random percentage between 0 and 100."""
        return round(random.uniform(0, 100), 2)

    @staticmethod
    def random_amount(min_val: float = 0, max_val: float = 1000000) -> float:
        """Generate a random monetary amount."""
        return round(random.uniform(min_val, max_val), 2)

    @staticmethod
    def random_choice(choices: List[Any]) -> Any:
        """Select a random item from a list."""
        return random.choice(choices)

    @staticmethod
    def random_boolean() -> bool:
        """Generate a random boolean value."""
        return random.choice([True, False])

    @staticmethod
    def random_text(min_words: int = 5, max_words: int = 20) -> str:
        """Generate random Lorem ipsum-style text."""
        words = [
            "lorem", "ipsum", "dolor", "sit", "amet", "consectetur", "adipiscing",
            "elit", "sed", "do", "eiusmod", "tempor", "incididunt", "ut", "labore",
            "et", "dolore", "magna", "aliqua", "enim", "ad", "minim", "veniam",
            "quis", "nostrud", "exercitation", "ullamco", "laboris", "nisi",
            "aliquip", "ex", "ea", "commodo", "consequat", "duis", "aute", "irure",
            "in", "reprehenderit", "voluptate", "velit", "esse", "cillum", "fugiat",
            "nulla", "pariatur", "excepteur", "sint", "occaecat", "cupidatat"
        ]
        word_count = random.randint(min_words, max_words)
        selected_words = random.choices(words, k=word_count)
        text = " ".join(selected_words)
        return text.capitalize() + "."

    @staticmethod
    def colombian_departments() -> List[str]:
        """Get list of Colombian departments."""
        return [
            "Amazonas", "Antioquia", "Arauca", "Atlántico", "Bolívar", "Boyacá",
            "Caldas", "Caquetá", "Casanare", "Cauca", "Cesar", "Chocó", "Córdoba",
            "Cundinamarca", "Guainía", "Guaviare", "Huila", "La Guajira", "Magdalena",
            "Meta", "Nariño", "Norte de Santander", "Putumayo", "Quindío", "Risaralda",
            "San Andrés y Providencia", "Santander", "Sucre", "Tolima", "Valle del Cauca",
            "Vaupés", "Vichada", "Bogotá D.C."
        ]

    @staticmethod
    def colombian_cities() -> List[str]:
        """Get list of major Colombian cities."""
        return [
            "Bogotá", "Medellín", "Cali", "Barranquilla", "Cartagena", "Cúcuta",
            "Bucaramanga", "Pereira", "Santa Marta", "Ibagué", "Pasto", "Manizales",
            "Neiva", "Soledad", "Armenia", "Villavicencio", "Soacha", "Valledupar",
            "Montería", "Itagüí", "Palmira", "Buenaventura", "Floridablanca", "Sincelejo"
        ]

    @staticmethod
    def political_parties() -> List[str]:
        """Get list of Colombian political parties."""
        return [
            "Centro Democrático", "Partido Liberal", "Partido Conservador",
            "Pacto Histórico", "Cambio Radical", "Partido de la U", "FARC",
            "Polo Democrático", "Verde", "MAIS", "ASI", "Colombia Justa Libres"
        ]

    @staticmethod
    def government_entities() -> List[str]:
        """Get list of Colombian government entities."""
        return [
            "DANE", "Minhacienda", "Banco de la República", "Registraduría",
            "MOE", "CNE", "Congreso", "Corte Constitucional", "Contraloría",
            "MinEducación", "MinSalud", "SISPRO", "Archivo General"
        ]