import asyncio
import aiohttp
import time


async def fetch_data(session, url):
    try:
        async with session.get(url, timeout=10) as response:
            return await response.status
    except Exception as e:
        return f"Error: {e}"

async def run_massive_request_load(urls):
    connector = aiohttp.TCPConnector(limit=500)  # Limit the number of concurrent connections
    async with aiohttp.ClientSession(connector=connector) as session:
        tasks = []
        for url in urls:
            tasks.append(fetch_data(session, url))
        
        # gather() run all 10,000 requests concurrently on one thread
        results = await asyncio.gather(*tasks)
        return results

if __name__ == "__main__":
    urls = ["https://api.example.com/data"] * 10000
    start = time.time()
    
    asyncio.run(run_massive_request_load(urls))
    
    print(f"Finished 10,000 requests in {time.time() - start:.2f} seconds")