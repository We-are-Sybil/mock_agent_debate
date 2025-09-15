"""Common data models and types for the basic agent."""

from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Union
from pydantic import BaseModel, Field


class DataCategory(str, Enum):
    """Categories of data providers."""
    ECONOMIC = "economic"
    ELECTORAL = "electoral"
    LEGAL = "legal"
    SOCIAL = "social"
    FACT_CHECKING = "fact_checking"
    MEDIA = "media"


class QueryRequest(BaseModel):
    """Standard query request model."""
    provider: str = Field(..., description="Name of the data provider")
    parameters: Dict[str, Any] = Field(default_factory=dict, description="Query parameters")
    limit: Optional[int] = Field(None, ge=1, le=1000, description="Maximum number of records to return")
    offset: Optional[int] = Field(None, ge=0, description="Number of records to skip")
    filters: Optional[Dict[str, Any]] = Field(None, description="Additional filters")


class DataRecord(BaseModel):
    """Standard data record model."""
    id: str = Field(..., description="Unique identifier")
    source: str = Field(..., description="Data source identifier")
    timestamp: datetime = Field(..., description="Record timestamp")
    data: Dict[str, Any] = Field(..., description="Record data")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Additional metadata")


class QueryResponse(BaseModel):
    """Standard query response model."""
    success: bool = Field(..., description="Whether the query was successful")
    data: List[DataRecord] = Field(default_factory=list, description="Retrieved data records")
    total_count: int = Field(0, description="Total number of records available")
    returned_count: int = Field(0, description="Number of records returned")
    query_time_ms: float = Field(..., description="Query execution time in milliseconds")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Response metadata")


class ProviderInfo(BaseModel):
    """Provider information model."""
    name: str = Field(..., description="Provider name")
    category: DataCategory = Field(..., description="Provider category")
    description: str = Field(..., description="Provider description")
    version: str = Field("1.0.0", description="Provider version")
    available_endpoints: List[str] = Field(..., description="Available data endpoints")
    schema_version: str = Field("1.0", description="Schema version")


class ErrorResponse(BaseModel):
    """Standard error response model."""
    success: bool = Field(False, description="Always false for error responses")
    error_code: str = Field(..., description="Error code")
    error_message: str = Field(..., description="Human-readable error message")
    details: Optional[Dict[str, Any]] = Field(None, description="Additional error details")
    timestamp: datetime = Field(default_factory=datetime.now, description="Error timestamp")