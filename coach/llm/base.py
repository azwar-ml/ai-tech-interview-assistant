"""LLM provider interface and typed provider errors."""

from collections.abc import Iterator
from typing import Protocol, TypeVar

from pydantic import BaseModel


class MissingKeyError(Exception):
    """Raised when a provider has no API key configured."""


class ProviderUnavailableError(Exception):
    """Raised when a provider cannot produce a reply."""


class StreamInterruptedError(Exception):
    """Raised when a provider fails after yielding text."""


class InvalidReplyError(Exception):
    """Raised when a provider cannot return valid structured data."""


T = TypeVar("T", bound=BaseModel)


class Provider(Protocol):
    model_name: str

    def stream(self, messages: list[dict[str, str]]) -> Iterator[str]:
        """Yield plain text from the provider."""

    def structured(
        self,
        messages: list[dict[str, str]],
        schema: type[T],
    ) -> T:
        """Return validated structured data."""
