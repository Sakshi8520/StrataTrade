import websockets, json, asyncio

async def test_unresponsive():
    async with websockets.connect("ws://localhost:8003/ws/prices") as websocket:
        message = {"action":"subscribe","symbol":"AAPL"}
        await websocket.send(json.dumps(message))
        while True:
            response = await websocket.recv()
            print("Server replied:",response)
asyncio.run(test_unresponsive())