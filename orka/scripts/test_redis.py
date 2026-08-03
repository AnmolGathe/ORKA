import asyncio

from app.queue.producer import enqueue_job


async def main():
    await enqueue_job("123")
    print(" Testing Job enqueued")


asyncio.run(main())