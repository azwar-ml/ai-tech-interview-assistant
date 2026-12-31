"""Check the configured AI providers."""

from dotenv import load_dotenv
from pydantic import BaseModel

from coach.llm.router import ProviderRouter


class HealthReply(BaseModel):
    ok: bool


def main() -> None:
    load_dotenv()
    router = ProviderRouter()
    health = router.health()
    for provider in router.providers:
        model_name = provider.model_name
        print(f"{model_name}: {health.get(model_name, 'Unavailable')}")
        try:
            provider.structured(
                [{"role": "user", "content": 'Return {"ok": true}'}],
                HealthReply,
            )
            print(f"{model_name} marking: works")
        except Exception as error:
            print(f"{model_name} marking: {error}")


if __name__ == "__main__":
    main()