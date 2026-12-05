from app.core.redis import redis_client as r
from app.custom_exceptions.redis_exception import RedisException
from redis.exceptions import RedisError


async def logout(refresh_token: str) -> None:
    pass
