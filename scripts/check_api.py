"""Check the configured AI providers."""

from dotenv import load_dotenv

from coach.llm.router import ProviderRouter


def main() -> None:
    load_dotenv()
    for model_name, result in ProviderRouter().health().items():
        print(f"{model_name}: {result}")


if __name__ == "__main__":
    main()