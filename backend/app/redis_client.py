from urllib.parse import urlparse
from arq import create_pool
from arq.connections import RedisSettings
from backend.app.config import settings

def get_redis_settings() -> RedisSettings:
    # Parse standard redis:// connection string
    url = urlparse(settings.REDIS_URL)
    host = url.hostname or "localhost"
    port = url.port or 6379
    password = url.password
    db = 0
    if url.path:
        try:
            db = int(url.path.lstrip("/"))
        except ValueError:
            pass
    return RedisSettings(host=host, port=port, password=password, database=db)

async def get_redis_pool():
    return await create_pool(get_redis_settings())
