"""Test-only fake providers."""

from collections.abc import Iterator
from typing import TypeVar

from pydantic import BaseModel

T = TypeVar("T", bound=BaseModel)


class FakeProvider:
    def __init__(
        self,
        model_name: str,
        mode: str = "success",
        missing_key: bool = False,
    ) -> None:
        self.model_name = model_name
        self.mode = mode
        self.missing_key = missing_key

    def stream(self, messages: list[dict[str, str]]) -> Iterator[str]:
        if self.missing_key:
            from coach.llm.base import MissingKeyError

            raise MissingKeyError("Missing key")
        if self.mode == "fail_start":
            from coach.llm.base import ProviderUnavailableError

            raise ProviderUnavailableError("Failed at start")
        if self.mode == "fail_mid":
            yield "first "
            raise RuntimeError("Failed midway")
        if self.mode == "nothing":
            return
        if self.mode == "success":
            yield "complete answer"

    def structured(
        self,
        messages: list[dict[str, str]],
        schema: type[T],
    ) -> T:
        if self.mode == "invalid":
            from coach.llm.base import InvalidReplyError

            raise InvalidReplyError("Invalid structured reply")
        return schema.model_validate({"value": "ok"})
