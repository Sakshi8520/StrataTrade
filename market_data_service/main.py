from fastapi import FastAPI,Depends,Request,HTTPException
from config import settings
import httpx
from market_data import get_stock_quote,validate_stock_symbol
from redis_client import redis_client,get_redis
from fastapi import WebSocket, WebSocketDisconnect
import json
from security import websocket_authorization
from pubsub_subsciber import subscribe
from contextlib import asynccontextmanager
import asyncio
from connection_manager import manager
from market_data import websocket_live



@asynccontextmanager
async def lifespan(app:FastAPI):
	subscriber_task = asyncio.create_task(subscribe())
	publisher_task = asyncio.create_task(websocket_live())
	print("ALPACA PUBLISHER TASK STARTED",flush=True)
	try:
		yield
	finally:
		publisher_task.cancel()
		subscriber_task.cancel()
		for task in (publisher_task,subscriber_task):
			try:
				await task
			except asyncio.CancelledError:
				pass
			try:
				await redis_client.aclose()
			except RedisError as exc:
				print(f"Redis shutdown error: {exc}")
	

app = FastAPI(title=settings.SERVICE_NAME,lifespan=lifespan)





@app.websocket("/ws/test")
async def test_socket(websocket:WebSocket):
	print("TEST ROUTE ENTERED",flush=True)
	await websocket.accept()
	await websocket.send_text("Connected")
	await websocket.close()
@app.get("/health")
def health():
	return {"status":"healthy"}
 

@app.get("/quote/{symbol}")
async def get_quote(symbol:str):
	response = await get_stock_quote(symbol)
	return response

@app.get("/redis/ping")
async def get_ping(redis_client=Depends(get_redis)):
	response = await redis_client.ping()
	return {"redis":response}

@app.websocket("/ws/prices")
async def websocket_prices(websocket:WebSocket,user_id:int=Depends(websocket_authorization)):
	print("WEBSOCKET ENDPOINT ENETERED",flush=True)
	await manager.connect(websocket)
	try:
		while True:
			message = await websocket.receive_text()
			try:
				data = json.loads(message)
			except json.JSONDecodeError:
				await websocket.send_json({"err":"Invalid JSON"})
				continue
			if "action" not in data or "symbol" not in data:
				await websocket.send_json({"error":"Missing required fields"})
				continue
			if isinstance(data["action"],str) and isinstance(data["symbol"],str): 
				action = data["action"].lower()
				symbol = data["symbol"].strip().upper()
				if not symbol:
					await websocket.send_json({"error":"Symbol cannot be empty"})
					continue
				
					

			else:
				await websocket.send_json({"error":"Action and symbol must be strings"})
				continue
			if action not in ("subscribe","unsubscribe"):
				await websocket.send_json({"error":"Invalid action"})
				continue
			if action == "subscribe":
				try:
					asset = await validate_stock_symbol(symbol)
				except httpx.HTTPStatusError as exc:
					print("Status:",exc.response.status_code)
					print("Response:",exc.response.text)
					#if exc.response.status_code==404:
					await websocket.send_json({"error":"Invalid symbol"})
					continue
					raise
				manager.subscribe(symbol,websocket)
				print("SUBSCRIBED:",symbol,flush=True)
				
			else:
				manager.unsubscribe(symbol,websocket)

			await websocket.send_json(data)
	except WebSocketDisconnect:
		manager.disconnect(websocket)
		print("Client disconnected")
		

@app.post("/broadcast/{symbol}")
async def broadcast(symbol:str):
	symbol = symbol.upper()
	try:
		asset = await validate_stock_symbol(symbol)
	except httpx.HTTPStatusError as exc:
		if exc.response.status_code == 404:
			raise HTTPException(status_code=404,detail="Invalid symbol")
		else:
			raise HTTPException(status_code=502,detail="Alpaca API returned an error")
	try:
		quote = await get_stock_quote(symbol)
	except httpx.TimeoutException:
		raise HTTPException(status_code=504,detail="Alpaca API request timed out")
	except httpx.HTTPStatusError:
		raise HTTPException(status_code=502,detail="Alpaca API returned an error")
	except httpx.RequestError:
		raise HTTPException(status_code=502,detail="Could not connect to Alpaca API")
	print(manager.subscription)
	count = await manager.broadcast(symbol,quote)

	return {"message":"quote broadcast successfully",
	"symbol":symbol,
	"subscribers_notified":count}