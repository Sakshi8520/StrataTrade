from redis_client import redis_client
import json
from connection_manager import manager
from redis.exceptions import RedisError

async def subscribe():
    pubsub = redis_client.pubsub()
    try:
        await pubsub.subscribe("AAPL","TSLA")
        print("Subscribed to AAPL and TSLA")
        async for message in pubsub.listen():
            if message["type"] == "message":
                data = message["data"].decode("utf-8")
                quote = json.loads(data)
                await manager.broadcast(quote["symbol"],quote)
                print(quote["symbol"],"Bid:",quote["bid_price"],"Ask:",quote["ask_price"])
    except RedisError as e:
        print(f"Redis error:{e}")
    except (json.JSONDecodeError, UnicodeDecodeError) as e:
        print(f"Invalid message received: {e}")
    finally:
        try:
            await pubsub.unsubscribe("AAPL","TSLA")
        except RedisError:
            print("Could not unsubscribe: Redis Unavailable")
        try:
            await pubsub.aclose()
        except RedisError:
            print("Could not close pub/sub connection: Redis Unavailable")