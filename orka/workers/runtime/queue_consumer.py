from app.queue.redis import redis_client
from app.telemetry.logging import  get_logger


logger = get_logger(__name__)

QUEUE_NAME = "job_queue"
async def consume_job() -> str:
    """
    Wait for the next job from Redis.
    """

    ## BRPOP blocks until work arrives, avoiding busy polling.
    # The worker sleeps until a job arrives.
    _, job_id = await redis_client.brpop(QUEUE_NAME)

    logger.info(f"Job received from queue: {job_id}")   

    return job_id