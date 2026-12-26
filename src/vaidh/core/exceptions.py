class VaidhError(Exception):
    """Base application error."""


class DataNotFoundError(VaidhError):
    """A requested supplied record or resource was not found."""


class DataValidationError(VaidhError):
    """Supplied data is malformed or inconsistent."""


class PermissionDeniedError(VaidhError):
    """A trusted actor is not permitted to perform an operation."""


class LLMConfigurationError(VaidhError):
    """LLM configuration is missing or invalid."""


class LLMProviderError(VaidhError):
    """An LLM provider call failed or returned an invalid result."""
