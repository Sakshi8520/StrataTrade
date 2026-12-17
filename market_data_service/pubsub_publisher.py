from redis_client import redis_client
import json
import WebSocket
from config import settings

async def publish():
    async with WebSocket.connect("wss://stream.data.alpaca.markets/v2/iex") as websocket:
        await websocket.recv()
        await websocket.send(json.dumps({
            "action":"auth",
            "key":settings.ALPACA_API_KEY,
            "secret":settings.ALPACA_SECRET_KEY
        }))
        message = await websocket.recv()
        response = json.loads(message)
        
    payload = json.dumps(quote)
    subscribers = await redis_client.publish("AAPL",payload)
    print(f"Published! subscribers reached: {subscribers}")