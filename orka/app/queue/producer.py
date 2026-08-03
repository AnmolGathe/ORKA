# app/queue/producer.py

from app.queue.redis import redis_client

QUEUE_NAME = "job_queue"


async def enqueue_job(job_id: str) -> None:
    await redis_client.lpush(
        QUEUE_NAME,
        job_id,
    )