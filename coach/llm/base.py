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


def provider_error_message(error: Exception) -> str:
    text = f"{error.__class__.__name__} {error}".lower()
    status = getattr(error, "status_code", None) or getattr(error, "status", None)
    code = getattr(error, "code", None)
    status_text = str(status or code or "")

    if "401" in status_text or "403" in status_text or "unauthorized" in text:
        return "Rejected API key"
    if "429" in status_text or "rate limit" in text or "too many requests" in text:
        return "Rate limit reached"
    if "404" in status_text or "model" in text and "not found" in text:
        return "Model not found"
    if "timeout" in text or "timed out" in text or "504" in status_text:
        return "Request timed out"
    return "Provider unavailable"


def pydantic_json_schema(schema: type[BaseModel]) -> dict:
    raw = schema.model_json_schema()
    definitions = raw.pop("$defs", {})

    def inline(value):
        if isinstance(value, dict):
            if "$ref" in value:
                ref = value["$ref"].rsplit("/", 1)[-1]
                resolved = definitions.get(ref, {})
                return inline(resolved)
            result = {}
            for key, item in value.items():
                if key in {"minimum", "maximum"}:
                    continue
                if key == "properties" and isinstance(item, dict):
                    result[key] = {
                        name: inline(property_schema)
                        for name, property_schema in item.items()
                    }
                else:
                    result[key] = inline(item)
            if "properties" in result and isinstance(result["properties"], dict):
                result["required"] = list(result["properties"].keys())
                result["additionalProperties"] = False
            return result
        if isinstance(value, list):
            return [inline(item) for item in value]
        return value

    result = inline(raw)
    result["required"] = list(result.get("properties", {}).keys())
    result["additionalProperties"] = False
    return result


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
