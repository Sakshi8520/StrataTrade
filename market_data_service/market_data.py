import httpx
from config import settings
import json
from redis_client import redis_client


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