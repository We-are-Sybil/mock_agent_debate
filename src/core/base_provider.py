"""Abstract base class for data providers."""

from abc import ABC, abstractmethod
from datetime import datetime
from typing import Any, Dict, List, Optional
import time

from .data_models import DataRecord, QueryRequest, QueryResponse, ProviderInfo, ErrorResponse
from .exceptions import QueryValidationError, DataProviderError


class BaseDataProvider(ABC):
    """Abstract base class for all data providers."""

    def __init__(self, name: str, category: str, description: str):
        self.name = name
        self.category = category
        self.description = description
        self.version = "1.0.0"

    @abstractmethod
    async def get_data(self, query: QueryRequest) -> QueryResponse:
        """
        Retrieve data based on query parameters.

        Args:
            query: Query request with parameters

        Returns:
            Query response with data records

        Raises:
            QueryValidationError: If query parameters are invalid
            DataProviderError: If data retrieval fails
        """
        pass

    @abstractmethod
    def get_schema(self) -> Dict[str, Any]:
        """
        Return the data schema for this provider.

        Returns:
            Dictionary describing the data schema
        """
        pass

    @abstractmethod
    def validate_query(self, query: QueryRequest) -> bool:
        """
        Validate query parameters.

        Args:
            query: Query request to validate

        Returns:
            True if query is valid

        Raises:
            QueryValidationError: If query parameters are invalid
        """
        pass

    @abstractmethod
    def get_available_endpoints(self) -> List[str]:
        """
        Get list of available data endpoints.

        Returns:
            List of endpoint names
        """
        pass

    def get_info(self) -> ProviderInfo:
        """
        Get provider information.

        Returns:
            Provider information model
        """
        return ProviderInfo(
            name=self.name,
            category=self.category,
            description=self.description,
            version=self.version,
            available_endpoints=self.get_available_endpoints(),
            schema_version="1.0"
        )

    async def execute_query(self, query: QueryRequest) -> QueryResponse:
        """
        Execute a query with validation and error handling.

        Args:
            query: Query request

        Returns:
            Query response
        """
        start_time = time.time()

        try:
            # Validate query
            if not self.validate_query(query):
                raise QueryValidationError(f"Invalid query parameters for provider {self.name}")

            # Execute query
            response = await self.get_data(query)

            # Update query time
            query_time_ms = (time.time() - start_time) * 1000
            response.query_time_ms = query_time_ms

            return response

        except Exception as e:
            query_time_ms = (time.time() - start_time) * 1000

            if isinstance(e, (QueryValidationError, DataProviderError)):
                raise
            else:
                raise DataProviderError(f"Unexpected error in provider {self.name}: {str(e)}")

    def _create_data_record(
        self,
        record_id: str,
        data: Dict[str, Any],
        metadata: Optional[Dict[str, Any]] = None
    ) -> DataRecord:
        """
        Create a standardized data record.

        Args:
            record_id: Unique record identifier
            data: Record data
            metadata: Optional metadata

        Returns:
            Standardized data record
        """
        return DataRecord(
            id=record_id,
            source=self.name,
            timestamp=datetime.now(),
            data=data,
            metadata=metadata or {}
        )