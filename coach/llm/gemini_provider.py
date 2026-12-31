"""Gemini provider adapter."""

import json
from collections.abc import Iterator
from typing import TypeVar

from google import genai
from pydantic import BaseModel, ValidationError

from coach.config import settings
from coach.llm.base import (
    InvalidReplyError,
    MissingKeyError,
    ProviderUnavailableError,
    StreamInterruptedError,
    provider_error_message,
)

T = TypeVar("T", bound=BaseModel)


class GeminiProvider:
    def __init__(self, model_name: str, api_key: str | None = None) -> None:
        self.model_name = model_name
        self.api_key = api_key or settings.GEMINI_API_KEY

    def stream(self, messages: list[dict[str, str]]) -> Iterator[str]:
        if not self.api_key:
            raise MissingKeyError("Gemini API key is missing.")
        yielded = False
        try:
            client = genai.Client(api_key=self.api_key)
            system_instruction = "\n".join(
                message["content"]
                for message in messages
                if message["role"] == "system"
            ) or None
            contents = [
                {
                    "role": "model" if message["role"] == "assistant" else "user",
                    "parts": [{"text": message["content"]}],
                }
                for message in messages
                if message["role"] != "system"
            ]
            stream = client.models.generate_content_stream(
                model=self.model_name,
                contents=contents,
                config={
                    "system_instruction": system_instruction,
                    "max_output_tokens": settings.MAX_COMPLETION_TOKENS,
                },
            )
            for chunk in stream:
                content = getattr(chunk, "text", "") or ""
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
                raise StreamInterruptedError(
                    f"{self.model_name} was interrupted."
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
            raise MissingKeyError("Gemini API key is missing.")
        client = genai.Client(api_key=self.api_key)
        system_instruction = "\n".join(
            message["content"]
            for message in messages
            if message["role"] == "system"
        ) or None
        contents = [
            {
                "role": "model" if message["role"] == "assistant" else "user",
                "parts": [{"text": message["content"]}],
            }
            for message in messages
            if message["role"] != "system"
        ]
        last_error: Exception | None = None
        for _ in range(2):
            try:
                response = client.models.generate_content(
                    model=self.model_name,
                    contents=contents,
                    config={
                        "response_mime_type": "application/json",
                        "response_schema": schema,
                        "system_instruction": system_instruction,
                        "max_output_tokens": settings.MAX_COMPLETION_TOKENS,
                    },
                )
                content = getattr(response, "text", "") or ""
                payload = json.loads(content)
                return schema.model_validate(payload)
            except (json.JSONDecodeError, ValidationError) as error:
                last_error = error
            except Exception as error:
                raise ProviderUnavailableError(
                    provider_error_message(error)
                ) from error
        raise InvalidReplyError(
            f"{self.model_name} returned invalid structured data."
        ) from last_error
