"""
Worker entry point.
Day 1: placeholder that starts cleanly and logs readiness.
Full LISTEN/NOTIFY + delivery logic comes in week 2.
"""
import asyncio
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger(__name__)


async def main() -> None:
    log.info("Worker starting — database listener not yet wired (day 1 placeholder)")
    # Keep the container alive so docker-compose doesn't restart-loop
    while True:
        await asyncio.sleep(60)


if __name__ == "__main__":
    asyncio.run(main())
