"""The SDK's front door.

::

    import asyncio
    from vida.client import Vida

    async def main():
        async with Vida() as vida:
            transcript = await vida.transcribe("talk.mp4")
            spanish = await vida.translate(transcript, "Spanish")
            spanish.save("talk.es.srt")

    asyncio.run(main())
"""

from __future__ import annotations

from importlib.metadata import PackageNotFoundError, version

from vida.client.core import Vida

try:
    __version__ = version("vida-client")
except PackageNotFoundError:  # running from a checkout that was never installed
    __version__ = "0.0.0"

__all__ = ["Vida", "__version__"]
