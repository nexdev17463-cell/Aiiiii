import asyncio

from app.core.logging import configure_logging
from app.telegram.bot import run_bot


def main() -> None:
    configure_logging()
    asyncio.run(run_bot())


if __name__ == "__main__":
    main()
