import asyncio
import websockets
import json

token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwianRpIjoiNmFjMGIyYzgtZWEyZS00MzUxLWI2NDItYWJhNTkwZjU0MzBiIiwiZXhwIjoxNzk3NDI4MTg5fQ.60sQdbrT7g2CiQE2yhsQcBKvZIY4Y57DnLSJCz3uBys"
async def test():
    headers = {"Authorization":f"Bearer {token}"}
    try:
        async with websockets.connect("ws://localhost:8003/ws/prices",additional_headers=headers) as websocket:
            print("Connected! JWT accepted")
            message = {
                "action":"subscribe",
                "symbol":"TSLA"}
            await websocket.send(json.dumps(message))
            while True:
                data = await websocket.recv()
                response = json.loads(data)
                print(response)
    except Exception as e:
        print("Connection rejected",e)
asyncio.run(test())