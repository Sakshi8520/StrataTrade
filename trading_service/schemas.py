from pydantic import BaseModel,model_validator
from datetime import datetime
from enums import OrderSide, OrderType, OrderStatus

class PlaceOrder(BaseModel):
	symbol : str
	side : OrderSide
	order_type : OrderType
	quantity : int
	limit_price : int | None

	@model_validator(mode="after")
	def check_order_type(self) -> "PlaceOrder":
		if self.order_type == "MARKET":
			if self.limit_price is not None:
				raise ValueError("Market orders cannot have a limit price")
		if self.order_type == "LIMIT":
			if self.limit_price is None or self.limit_price <= 0:
				raise ValueError("Limit orders require a positive limit price")
		return self
