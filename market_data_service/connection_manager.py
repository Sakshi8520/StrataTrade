from fastapi import FastAPI
import asyncio
from fastapi import WebSocket,WebSocketDisconnect




class ConnectionManager:
	def __init__(self):
		self.active_connections = []
		self.subscription = {}

	async def connect(self,websocket:WebSocket):
		await websocket.accept()
		self.active_connections.append(websocket)	

	def disconnect(self,websocket:WebSocket):
		if websocket in self.active_connections:
			self.active_connections.remove(websocket)
		for symbol,subscribers in list(self.subscription.items()):
			if websocket in subscribers:
				subscribers.remove(websocket)
			if not subscribers:
				self.subscription.pop(symbol,None)

	def subscribe(self,symbol:str,websocket:WebSocket):
		subscribers = self.subscription.setdefault(symbol,[])
		if websocket not in subscribers:
			subscribers.append(websocket)

	def unsubscribe(self,symbol:str,websocket:WebSocket):
		subscribers = self.subscription.get(symbol,[])
		if websocket in subscribers:
			subscribers.remove(websocket)
		if not subscribers:
			self.subscription.pop(symbol,None)

	async def broadcast(self,symbol:str,quote:dict):
		subscribers = self.subscription.get(symbol,[])
		count = 0
		for websocket in list(subscribers):
			try:
				await websocket.send_json(quote)
				count += 1
			except WebSocketDisconnect:
				self.disconnect(websocket)
		return count

manager = ConnectionManager()