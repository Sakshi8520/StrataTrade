from enum import Enum

class OrderSide(str, Enum):  
	BUY = "BUY"
	SELL = "SELL"

class OrderType(str, Enum):
	MARKET = "MARKET"
	LIMIT = "LIMIT"

class OrderStatus(str,Enum):
	pending = "pending"
	partially_filled = "partially filled"
	filled = "filled" 
	cancelled = "cancelled"
	rejected = "rejected"