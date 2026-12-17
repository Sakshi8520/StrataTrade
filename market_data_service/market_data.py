import httpx
from config import settings
import json
from redis_client import redis_client
import websockets


async def get_stock_quote(symbol:str):
	symbol = symbol.upper()
	headers = {
	"APCA-API-KEY-ID":settings.ALPACA_API_KEY,
	"APCA-API-SECRET-KEY":settings.ALPACA_SECRET_KEY
	}
	cached_key = f"quote:{symbol}"
	cached_quote = await redis_client.get(cached_key)
	if cached_quote:
		return json.loads(cached_quote)
	async with httpx.AsyncClient() as client:
		response = await client.get(f"https://data.alpaca.markets/v2/stocks/{symbol}/quotes/latest",headers=headers)
		response.raise_for_status()
		quote = response.json()
		await redis_client.set(cached_key,json.dumps(quote),ex=5)
		return quote


async def validate_stock_symbol(symbol:str):
	symbol = symbol.upper()
	headers = {
		"APCA-API-KEY-ID":settings.ALPACA_API_KEY,
		"APCA-API-SECRET-KEY":settings.ALPACA_SECRET_KEY
	}
	cached_key = f"asset:{symbol}"
	cached_asset = await redis_client.get(cached_key)
	if cached_asset: 
		return json.loads(cached_asset)
	async with httpx.AsyncClient() as client:
		response = await client.get(f"https://paper-api.alpaca.markets/v2/assets/{symbol}",headers=headers)
		response.raise_for_status()
		asset = response.json()
		await redis_client.set(cached_key,json.dumps(asset),ex=10)
		return asset


async def websocket_live():
	async with websockets.connect("wss://stream.data.alpaca.markets/v2/iex") as websocket:
		welcome = json.loads(await websocket.recv())
		print("WELCOME",welcome)
		print("Connecting to alpaca....",flush=True)
		await websocket.send(json.dumps({
			"action": "auth",
			"key":settings.ALPACA_API_KEY,
			"secret":settings.ALPACA_SECRET_KEY
		}))
		response = json.loads(await websocket.recv())
		print("AUTH RESPONSE:",response)
		print("Connectied to alpaca",flush=True)
		if response[0]["msg"] != "authenticated":
			raise RuntimeError("Alpaca authentication failed")
		await websocket.send(json.dumps({
			"action":"subscribe",
			"quotes":["AAPL","TSLA"]
		}
		))
		subscription_response = json.loads(await websocket.recv())
		print("Subscription:",subscription_response)
		async for message in websocket:
			data = json.loads(message)
			#print("Market data:",data)
			print("Received from alpaca:",message,flush=True)
			for item in data:
				quote = {
					"symbol":item["S"],
					"bid_price":item["bp"],
					"ask_price":item["ap"]
				}
				if quote["bid_price"] <= 0 and quote["ask_price"] <= 0:
					print("Invalid Bid and Ask")
					continue
				elif quote["ask_price"] <= 0:
					quote["ask_price"] = None
				elif quote["bid_price"] <= 0:
					quote["bid_price"] = None
				message = json.dumps(quote)
				print("Publishing:',quote")
				try:
					await redis_client.publish(f"{quote['symbol']}",message)
					print("Published to Redis")
				except RedisError as exc:
					print(f"Redis publish error: {exc}")

				