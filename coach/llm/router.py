"""Provider router with before-first-text failover."""

from collections.abc import Iterator

from pydantic import BaseModel

from coach.config import settings
from coach.llm.base import (
    MissingKeyError,
    Provider,
    ProviderUnavailableError,
    StreamInterruptedError,
    provider_error_message,
)
from coach.llm.gemini_provider import GeminiProvider
from coach.llm.groq_provider import GroqProvider


class ProviderRouter:
    def __init__(self, providers: list[Provider] | None = None) -> None:
        self.providers = providers or [
            GroqProvider(settings.PRIMARY_MODEL),
            GeminiProvider(settings.GEMINI_MODEL),
            GroqProvider(settings.BACKUP_MODEL),
        ]

    def stream(self, messages: list[dict[str, str]]) -> Iterator[str]:
        for provider in self.providers:
            yielded_text = False
            try:
                for text in provider.stream(messages):
                    if text:
                        yielded_text = True
                        yield text
                if not yielded_text:
                    raise ProviderUnavailableError(
                        f"{provider.model_name} returned no text."
                    )
                return
            except StreamInterruptedError:
                raise
            except (MissingKeyError, ProviderUnavailableError):
                if yielded_text:
                    raise StreamInterruptedError(
                        f"{provider.model_name} was interrupted."
                    )
                continue
            except Exception as error:
                if yielded_text:
                    raise StreamInterruptedError(
                        f"{provider.model_name} was interrupted."
                    ) from error
                continue
        raise ProviderUnavailableError(
            "No AI provider is currently available."
        )

    def structured(
        self,
        messages: list[dict[str, str]],
        schema: type[BaseModel],
    ) -> BaseModel:
        last_error: Exception | None = None
        for provider in self.providers:
            try:
                return provider.structured(messages, schema)
            except MissingKeyError as error:
                last_error = error
            except Exception as error:
                last_error = error
        raise ProviderUnavailableError(
            "No AI provider is currently available."
        ) from last_error

    def health(self) -> dict[str, str]:
        results: dict[str, str] = {}
        for provider in self.providers:
            try:
                text = "".join(
                    chunk
                    for chunk in provider.stream(
                        [{"role": "user", "content": "Reply with exactly: OK"}]
                    )
                )
                results[provider.model_name] = (
                    "OK" if text.strip() else "No text returned"
                )
            except MissingKeyError:
                results[provider.model_name] = "API key missing"
            except ProviderUnavailableError as error:
                results[provider.model_name] = str(error)
            except Exception as error:
                results[provider.model_name] = provider_error_message(error)
        return results
