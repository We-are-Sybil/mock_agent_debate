# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Goals

This project implements a mock MCP (Model Context Protocol) server that simulates Colombian institutional data sources for debate and fact-checking purposes. The server provides dummy data endpoints for the following categories:

### Economic Data
- **DANE**: GDP, inflation, employment, poverty statistics
- **Minhacienda**: Budget allocations, public debt, revenue data
- **Banco República**: Interest rates, monetary reserves, financial indicators

### Electoral Data
- **Registraduría**: Electoral results, voter registration, candidate data
- **MOE**: Campaign financing, electoral monitoring
- **CNE**: Electoral fines, sanctions, compliance data

### Legal Framework
- **Congreso**: Legislative bills, voting records, session transcripts
- **Corte Constitucional**: Constitutional rulings, jurisprudence
- **Contraloría**: Audit reports, fiscal findings, public accountability

### Social Data
- **MinEducación**: Educational coverage, quality metrics, institutional data
- **MinSalud**: Health indicators, public health statistics
- **SISPRO**: Integrated public health system data

### Fact-Checking
- **ColombiaCheck**: Fact verification database, claim tracking
- **La Silla Vacía**: Political monitoring, politician tracking
- **Transparencia**: Government contracts, public procurement bids

### Media and Archive
- **Archivo General**: Historical government documents, official records
- **Hemeroteca**: Historical press archives, media coverage
- **YouTube/Redes**: Historical political statements, social media archives

## Project Architecture

### Design Principles
- **Modular Design**: Each data category is implemented as a separate module
- **Abstract Base Classes**: Use abstract classes to define consistent interfaces
- **Dependency Injection**: Enable easy testing and mock implementations
- **Type Safety**: Utilize Python type hints throughout the codebase
- **Clean Separation**: Separate concerns between data models, services, and API endpoints

### Directory Structure
```
basic_agent/
├── src/
│   ├── core/                    # Core abstractions and interfaces
│   │   ├── __init__.py
│   │   ├── base_provider.py     # Abstract base class for data providers
│   │   ├── data_models.py       # Common data models and types
│   │   └── exceptions.py        # Custom exceptions
│   ├── providers/               # Data provider implementations
│   │   ├── __init__.py
│   │   ├── economic/            # Economic data providers
│   │   ├── electoral/           # Electoral data providers
│   │   ├── legal/               # Legal framework providers
│   │   ├── social/              # Social data providers
│   │   ├── fact_checking/       # Fact-checking providers
│   │   └── media/               # Media and archive providers
│   ├── server/                  # MCP server implementation
│   │   ├── __init__.py
│   │   ├── handlers.py          # Request handlers
│   │   └── routes.py            # Route definitions
│   └── utils/                   # Utilities and helpers
│       ├── __init__.py
│       └── data_generator.py    # Mock data generation utilities
├── tests/                       # Test suite
├── pyproject.toml               # Project configuration and dependencies
└── main.py                      # Application entry point
```

### Implementation Guidelines

#### Abstract Base Classes
Each data category should implement a common interface:

```python
from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional

class BaseDataProvider(ABC):
    @abstractmethod
    async def get_data(self, query: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Retrieve data based on query parameters."""
        pass

    @abstractmethod
    def get_schema(self) -> Dict[str, Any]:
        """Return the data schema for this provider."""
        pass

    @abstractmethod
    def validate_query(self, query: Dict[str, Any]) -> bool:
        """Validate query parameters."""
        pass
```

#### File Organization
- Each institutional source should be implemented in its own file
- Related institutions can be grouped in the same module directory
- Use factory patterns for provider instantiation
- Implement comprehensive error handling and logging

#### Code Quality Standards
- Follow PEP 8 style guidelines
- Use type hints for all function signatures
- Implement comprehensive docstrings
- Write unit tests for all providers
- Use dependency injection for external dependencies

## Development Setup

### Requirements
- Python 3.9+
- uv (for package management)
- MCP Python SDK
- FastAPI or similar ASGI framework
- Pydantic for data validation

### Common Commands
```bash
# Install dependencies
uv sync

# Run the server
uv run python main.py

# Run tests
uv run pytest tests/

# Type checking
uv run mypy src/

# Code formatting
uv run black src/ tests/
uv run isort src/ tests/

# Linting
uv run flake8 src/ tests/

# Add new dependencies
uv add <package-name>

# Add development dependencies
uv add --dev <package-name>
```

## Usage

The MCP server provides tools for querying Colombian institutional data. Each provider supports:
- Data retrieval with filtering and pagination
- Schema introspection
- Query validation
- Mock data generation for testing scenarios

Example usage:
```python
# Query DANE for unemployment data
result = await dane_provider.get_data({
    "indicator": "unemployment_rate",
    "period": "2024-Q1",
    "region": "Bogotá"
})
```

