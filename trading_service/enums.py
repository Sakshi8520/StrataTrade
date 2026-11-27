from enum import Enum

class OrderSide(str, Enum):  
	BUY = "BUY"
	SELL = "SELL"

class OrderType(str, Enum):
	MARKET = "MARKET"
	LIMIT = "LIMIT"