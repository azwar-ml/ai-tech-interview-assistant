"""Groq provider adapter."""

import json
from collections.abc import Iterator
from typing import TypeVar

from groq import Groq
from pydantic import BaseModel, ValidationError

from coach.config import settings
from coach.llm.base import (
    InvalidReplyError,
    MissingKeyError,
    ProviderUnavailableError,
    provider_error_message,
    pydantic_json_schema,
)

T = TypeVar("T", bound=BaseModel)


class GroqProvider:
    def __init__(self, model_name: str, api_key: str | None = None) -> None:
        self.model_name = model_name
        self.api_key = api_key or settings.GROQ_API_KEY

    def stream(self, messages: list[dict[str, str]]) -> Iterator[str]:
        if not self.api_key:
            raise MissingKeyError("Groq API key is missing.")
        yielded = False
        try:
            client = Groq(api_key=self.api_key)
            stream = client.chat.completions.create(
                model=self.model_name,
                messages=messages,
                max_completion_tokens=settings.MAX_COMPLETION_TOKENS,
                reasoning_effort="low",
                stream=True,
            )
            for chunk in stream:
                if not getattr(chunk, "choices", None):
                    continue
                content = getattr(chunk.choices[0].delta, "content", "") or ""
                if content:
                    yielded = True
                    yield content
            if not yielded:
                raise ProviderUnavailableError(
                    f"{self.model_name} returned no text."
                )
        except MissingKeyError:
            raise
        except ProviderUnavailableError:
            raise
        except Exception as error:
            if yielded:
                from coach.llm.base import StreamInterruptedError

                raise StreamInterruptedError(
                    f"{self.model_name} stream interrupted."
                ) from error
            raise ProviderUnavailableError(
                provider_error_message(error)
            ) from error

    def structured(
        self,
        messages: list[dict[str, str]],
        schema: type[T],
    ) -> T:
        if not self.api_key:
            raise MissingKeyError("Groq API key is missing.")
        client = Groq(api_key=self.api_key)
        last_error: Exception | None = None
        for _ in range(2):
            try:
                response = client.chat.completions.create(
                    model=self.model_name,
                    messages=messages,
                    max_completion_tokens=settings.MAX_COMPLETION_TOKENS,
                    reasoning_effort="low",
                    response_format={
                        "type": "json_schema",
                        "json_schema": {
                            "name": schema.__name__,
                            "strict": True,
                            "schema": pydantic_json_schema(schema),
                        },
                    },
                )
                if not response.choices:
                    last_error = InvalidReplyError(
                        "Groq returned no structured reply."
                    )
                    continue
                content = response.choices[0].message.content or ""
                try:
                    payload = json.loads(content)
                    return schema.model_validate(payload)
                except (json.JSONDecodeError, ValidationError) as error:
                    last_error = error
            except MissingKeyError:
                raise
            except InvalidReplyError:
                raise
            except Exception as error:
                raise ProviderUnavailableError(
                    provider_error_message(error)
                ) from error
        raise InvalidReplyError(
            f"{self.model_name} returned invalid structured data."
        ) from last_error
