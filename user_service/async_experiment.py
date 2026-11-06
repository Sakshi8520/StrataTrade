import asyncio  

async def task_a():
	print("A started")
	await asyncio.sleep(3)
	print("A finished")

async def task_b():
	print("B started")
	print("B finished")

async def main():
	task1 = asyncio.create_task(task_a())
	task2 = asyncio.create_task(task_b())
	await task1
	await task2

asyncio.run(main())


async def stock_price():
	print("Fetching stock price...")
	await asyncio.sleep(1)
	#print("Stock price received")
	#return 180
	raise ValueError("Stock API failed!")


async def exchange_rate():
	print("Fetching exhange rate...")
	try:
		await asyncio.sleep(5)
		print("Exchange rate received!")
		#return 83
	except asyncio.CancelledError:
		print("Exchange rate task was cancelled!")
		raise 


async def main():
	#results = await asyncio.gather(stock_price(),exchange_rate())
	#print(results)
	async with asyncio.TaskGroup() as group:
		group.create_task(stock_price())
		group.create_task(exchange_rate())
		print("All tasks completed!")
asyncio.run(main())