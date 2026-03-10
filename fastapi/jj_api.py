import redis.asyncio as redis
async def get_redis_client(db_num):
    client = redis.Redis(host='localhost', port=6379, db=db_num ,decode_responses=True,password="jiangxingyu2005",)
    await client.ping()
    return client
