import asyncio
import websockets
async def test():
    async with websockets.connect("ws://localhost:8003/ws/prices") as ws:
        print(await ws.recv())
asyncio.run(test())