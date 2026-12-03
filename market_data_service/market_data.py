import httpx
from config import settings


async def get_stock_quote(symbol:str):
	headers = {
	"APCA-API-KEY-ID":settings.ALPACA_API_KEY,
	"APCA-API-SECRET-KEY":settings.ALPACA_SECERT_KEY
	}
	async with httpx.AsyncClient() as client:
		response = await client.get("https://data.alpaca.markets/v2/stocks/{symbol}/quotes/latest",headers=headers)
		response.raise_for_status()
		return response.json()