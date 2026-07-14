from backend.app.redis_client import get_redis_settings
from backend.app.db import init_db
from backend.app.vector_db import init_vector_db
from backend.app.queue.tasks import run_analysis_task, resume_analysis_task

async def startup(ctx):
    print("\n=== Background Worker Startup ===")
    # Initialize Relational DB (Postgres SQLModel tables) + LangGraph Checkpointer tables
    await init_db()
    
    # Initialize Vector DB connection (Qdrant verification)
    init_vector_db()
    print("All databases and infrastructures ready for jobs.")

async def shutdown(ctx):
    print("\n=== Background Worker Shutdown ===")
    print("Worker stopped.")

class WorkerSettings:
    """arq Worker Configuration Settings"""
    functions = [run_analysis_task, resume_analysis_task]
    redis_settings = get_redis_settings()
    on_startup = startup
    on_shutdown = shutdown
