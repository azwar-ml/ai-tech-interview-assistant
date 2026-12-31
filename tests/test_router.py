
from pydantic import BaseModel

from coach.llm.base import ProviderUnavailableError, StreamInterruptedError
from coach.llm.router import ProviderRouter
from tests.fakes import FakeProvider


class StructuredResult(BaseModel):
    value: str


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
