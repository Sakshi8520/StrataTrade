import asyncio
import time
import aiohttp 

async def fetch(session,url):
	async with session.get(url) as response:
		data = await response.json()
		print(f"Received response: {response.status}")
		return data 

async def main():
	urls = ["http://jsonplaceholder.typicode.com/posts/1", 
		"http://jsonplaceholder.typicode.com/posts/2"]
	start = time.perf_counter()
	async with aiohttp.ClientSession() as session:
		results = await asyncio.gather(fetch(session,urls[0]),  
			fetch(session,urls[1]))
		#result1 = await fetch(session,urls[0])
		#result2 = await fetch(session,urls[1])
		print(f"Total time: {time.perf_counter()-start:.2f} seconds")
		print(results)

asyncio.run(main())