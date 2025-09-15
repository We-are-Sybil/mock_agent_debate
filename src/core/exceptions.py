"""Custom exceptions for the basic agent."""


class BasicAgentError(Exception):
    """Base exception for basic agent errors."""
    pass


class DataProviderError(BasicAgentError):
    """Exception raised when data provider encounters an error."""
    pass


class QueryValidationError(BasicAgentError):
    """Exception raised when query validation fails."""
    pass


class DataNotFoundError(BasicAgentError):
    """Exception raised when requested data is not found."""
    pass


class ConfigurationError(BasicAgentError):
    """Exception raised when configuration is invalid."""
    pass