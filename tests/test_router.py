
from pydantic import BaseModel

from coach.llm.base import (
    ProviderUnavailableError,
    StreamInterruptedError,
    provider_error_message,
    pydantic_json_schema,
)
from coach.llm.router import ProviderRouter
from tests.fakes import FakeProvider


class StructuredResult(BaseModel):
    value: str


class NestedStructuredResult(BaseModel):
    value: str
    nested: StructuredResult


def collect(router: ProviderRouter) -> str:
    return "".join(
        router.stream([{"role": "user", "content": "Say hello"}])
    )


def test_router_uses_successful_provider():
    router = ProviderRouter([FakeProvider("primary", "success")])
    assert collect(router) == "complete answer"


def test_router_switches_after_start_failure():
    router = ProviderRouter([
        FakeProvider("primary", "fail_start"),
        FakeProvider("backup", "success"),
    ])
    assert collect(router) == "complete answer"


def test_router_does_not_restart_after_midstream_failure():
    router = ProviderRouter([
        FakeProvider("primary", "fail_mid"),
        FakeProvider("backup", "success"),
    ])
    try:
        collect(router)
    except StreamInterruptedError:
        pass
    else:
        raise AssertionError("Expected an interrupted stream error")


def test_router_switches_when_provider_returns_nothing():
    router = ProviderRouter([
        FakeProvider("primary", "nothing"),
        FakeProvider("backup", "success"),
    ])
    assert collect(router) == "complete answer"


def test_router_invalid_structured_reply_fails_over():
    router = ProviderRouter([
        FakeProvider("primary", "invalid"),
        FakeProvider("backup", "success"),
    ])
    assert router.structured([], StructuredResult).value == "ok"


def test_router_raises_when_every_provider_fails():
    router = ProviderRouter([
        FakeProvider("primary", "fail_start"),
        FakeProvider("backup", "nothing"),
    ])
    try:
        collect(router)
    except ProviderUnavailableError:
        pass
    else:
        raise AssertionError("Expected providers unavailable error")


def test_provider_error_messages():
    class StatusError(Exception):
        status_code = 401

    assert provider_error_message(StatusError()) == "Rejected API key"

    class RateError(Exception):
        status_code = 429

    assert provider_error_message(RateError()) == "Rate limit reached"

    class ModelError(Exception):
        status_code = 404

    assert provider_error_message(ModelError()) == "Model not found"

    assert provider_error_message(TimeoutError("Request timed out")) == (
        "Request timed out"
    )
    assert provider_error_message(RuntimeError("unknown")) == (
        "Provider unavailable"
    )


def test_pydantic_schema_is_strict_and_flat():
    schema = pydantic_json_schema(NestedStructuredResult)
    assert "$ref" not in str(schema)
    assert schema["additionalProperties"] is False
    assert set(schema["required"]) == {"value", "nested"}
    assert (
        schema["properties"]["nested"]["additionalProperties"] is False
    )
    assert set(schema["properties"]["nested"]["required"]) == {
        "value",
    }
