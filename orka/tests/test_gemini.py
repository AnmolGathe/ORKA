import asyncio

from app.core.config import settings
from litellm import acompletion


async def main():
    response = await acompletion(
        model=settings.ORKA_AI_MODEL,
        api_key=settings.ORKA_AI_API_KEY,
        messages=[{"role": "user", "content": "Reply with exactly: GEMINI_OK"}],
    )

    print(response.choices[0].message.content)


asyncio.run(main())