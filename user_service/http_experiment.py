import asyncio
import time


async def request_a():
	print("Request A started")
	await asyncio.sleep(3)
	print("Request A finished")

async def request_b():
	print("Request B started")
	await asyncio.sleep(2)
	print("Request B finished")

async def main():
	start = time.perf_counter()
	await asyncio.gather(request_a(),request_b())
	print(f"Total time: {time.perf_counter()-start:.2f} seconds")

asyncio.run(main())