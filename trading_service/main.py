from fastapi import FastAPI,Depends,Request,HTTPException
from sqlalchemy.orm import Session
from database import get_db
from typing import Annotated
from sqlalchemy import select
from datetime import datetime 
from security import get_current_user
from schemas import PlaceOrder 
from sqlalchemy.ext.asyncion import AsyncSession
from database import Orders
from enums import OrderSide, OrderType, OrderStatus

app = FastAPI()

@app.post("/placeOrder")
async def place_order(request:PlaceOrder,db:Annotated[AsyncSession,Depends(get_db)],user_id:int=Depends(get_current_user)):
	new_order = Orders(symbol=request.symbol, 
		side = request.OrderSide,
		order_type = request.OrderType,
		quantity=request.quantity,
		limit_price=request.limit_price,
		user_id=user_id,
		status=OrderStatus.pending)
	try:
		db.add(new_order)
		await db.commit()
		await db.refresh(new_order)
	except Exception:
		await db.rollback()
		raise
	return {"message":"Order placed successfully",
"id":new_order.id,
"symbol":new_order.symbol,
"side":new_order.side,
"quantity":new_order.quantity,
"order_type":new_order.order_type,
"status":new_order.status

}

@app.get("/OrderHistory")
async def order_history(db:Annotated[AsyncSession,Depends(get_db)],user_id:int=Depends(get_current_user)):
	stmt = select(Orders).where(Orders.user_id==user_id).order_by(Orders.created_at.desc())
	orders = (await db.execute(stmt)).scalars().all()
	result = []
	for order in orders:
		result.append({
			"id":order.id,
			"side":order.side,
			"order_type":order.order_type,
			"symbol":order.symbol,
			"quantity":order.quantity,
			"status":order.status,
			"filled_quantity":order.filled_quantity,
			"limit_price":order.limit_price
			})
	return result

@app.get("/orders/{order_id}")
async def order(order_id:int,db:Annotated[AsyncSession,Depends(get_db)],user_id:int=Depends(get_current_user)):
	stmt = select(Orders).where(Orders.user_id==user_id,
		Orders.id==order_id)
	result = await db.execute(stmt)
	order = result.scalar_one_or_none()
	if order is None:
		raise HTTPException(status_code=404,detail="Order not found")
	return {"id":order.id,
"symbol":order.symbol,
"side":order.side,
"quantity":order.quantity,
"order_type":order.order_type,
"status":order.status}

@app.get("/orders/{order_id}")
async def cancel_order(order_id:int,db:Annotated[AsyncSession,Depends(get_db)],user_id:int=Depends(get_current_user)):
	stmt = select(Orders).where(Orders.id==order_id,Orders.user_id==user_id)
	order = await db.execute(stmt).scalar_one_or_none()
	if order is None:
		raise HTTPException(status_code=404,detail="No such order found")
	if order.status in (OrderStatus.pending,OrderStatus.partially_filled): 
		order.status = OrderStatus.cancelled 
		await db.commit()
	else:
		raise HTTPException(status_code=400,detail="Order cannot be cancelled")


@app.post("/orders/{order_id}/buy")
async def buy_order(order_id:int,db:Annotated[AsyncSession,Depends(get_db)],user_id:int=Depends(get_current_user)):
	async with db.begin():
		stmt = select(Orders).where(Orders.id==order_id,Orders.user_id==user_id).with_for_update()
		existing_order = (await db.execute(stmt)).scalar_one_or_none()
		if existing_order is None:
			raise HTTPException(status_code=404,detail="No such order found")
		if existing_order.side != OrderSide.BUY:
			raise HTTPException(status_code=400,detail="This endpoint only executes BUY orders")
		if existing_order.status in (OrderStatus.pending,OrderStatus.partially_filled):
			remaining_quantity = existing_order.quantity - existing_order.filled_quantity
			if remaining_quantity <= 0:
				raise HTTPException(status_code=409,detail="remaining_quantity cannot be negative")
			market_price = 100
			available_shares = 4 
			if available_shares <= 0:
				raise HTTPException(status_code=409,detail="No available shares to execute")
		    if existing_order.order_type == OrderType.MARKET and existing_order.limit_price is not None:
		    	raise HTTPException(status_code=409,detail="Market orders cannot have a limit price")
			if existing_order.order_type == OrderType.LIMIT and market_price > existing_order.limit_price:
				raise HTTPException(status_code=409,detail="Market price exceeds limit price")
			executed_quantity = min(available_shares,remaining_quantity)
			existing_order.filled_quantity += executed_quantity
			trade_value = executed_quantity * market_price
			if existing_order.filled_quantity == existing_order.quantity:
				existing_order.status = OrderStatus.filled 
			else:
				existing_order.status = OrderStatus.partially_filled
		else: 
			raise HTTPException(status_code=404,detail="Order cannot be completed")
		new_trade = Trades(
			order_id=existing_order.id,
			executed_quantity=executed_quantity,
			execution_price=market_price,
			trade_value=trade_value)
	
		db.add(new_trade)
	return {
"id":order_id,
"status":existing_order.status,
"executed_quantity":executed_quantity,
"filled_quantity":existing_order.filled_quantity,
"remaining_quantity":remaining_quantity,
"market_price":market_price,
"trade_value":trade_value}

@app.post("/orders/sell/{order_id}")
async def sell_orders(order_id:int,db:Annotated[AsyncSession,Depends(get_db)],user_id:int=Depends(get_current_user)):
	async with db.begin():
		stmt = select(Orders).where(Orders.user_id==user_id,Orders.id==order_id).with_for_update()
		existing_order = (await db.execute(stmt)).scalar_one_or_none()
		if existing_order is None:
			raise HTTPException(status_code=404,detail="No such order found")
		if existing_order.side != OrderSide.SELL:
			raise HTTPException(status_code=400,detail="This endpoint only executes SELL orders")
		if existing_order.status in (OrderStatus.pending,OrderStatus.partially_filled):
			remaining_quantity = existing_order.quantity - existing_order.filled_quantity
			if remaining_quantity <= 0:
				raise HTTPException(status_code=409,detail="No remaining quantity to execute")
			market_price = 100
			available_holdings = 10
			if available_holdings <= 0:
				raise HTTPException(status_code=409,detail="No available holdings to sell")
			if existing_order.order_type == OrderType.MARKET and existing_order.limit_price is not None:
				raise HTTPException(status_code=409,detail="Market orders cannot have a limit price")
			if existing_order.order_type == OrderType.LIMIT and market_price < existing_order.limit_price:
				raise HTTPException(status_code=409,detail="Market price is below limit price")
			executed_quantity = min(available_holdings,remaining_quantity)
			existing_order.filled_quantity += executed_quantity
			trade_value = executed_quantity * market_price
			if existing_order.filled_quantity == existing_order.quantity:
				existing_order.status = OrderStatus.filled 
			else:
				existing_order.status = OrderStatus.partially_filled
		else:
			raise HTTPException(status_code=404,detail="Order cannot be completed")
		new_trade = Trades(
			order_id=existing_order.id,
			executed_quantity=executed_quantity,
			execution_price=market_price,
			trade_value=trade_value)
		db.add(new_trade)
	return {
"id":order_id,
"status":existing_order.status,
"executed_quantity":executed_quantity,
"filled_quantity":existing_order.filled_quantity,
"remaining_quantity":remaining_quantity,
"market_price":market_price,
"trade_value":trade_value}


