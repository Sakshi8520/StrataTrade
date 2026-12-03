from fastapi import FastAPI,Depends,Request,HTTPException
from config import settings
import httpx
from market_data import get_stock_quote

app = FastAPI(title=settings.SERVICE_NAME)


@app.get("/health")
def health():
	return {"status":"healthy"}
 

@app.get("/qoute/{symbol}")
async def get_quote(symbol:str):
	response = await get_stock_quote(symbol)
	return response