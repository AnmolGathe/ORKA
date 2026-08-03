# source .venv/bin/activate
docker-compose start

# Start server
uvicorn app.main:app --reload --host 0.0.0.0

# To get inside Database 
docker exec -it orka-postgres psql -U orka -d orka

# To access redis CLI
docker exec -it orka-redis redis-cli # and if u want to check the queue:-> LLEN job_queue

# To temperory check-run worker
python -m workers.worker

# to update Database Changes
alembic revision --autogenerate -m "add cancelled job status"
# to apply changes
alembic upgrade head