import asyncio
import websockets 
import json

async def test_connection():
    async with websockets.connect("ws://localhost:8003/ws/prices") as websocket:
        message = {"action":"subscribe","symbol":"AAPL"}
        await websocket.send(json.dumps(message))
        while True:
            response = await websocket.recv()
            print("Server replied:",response)
asyncio.run(test_connection())