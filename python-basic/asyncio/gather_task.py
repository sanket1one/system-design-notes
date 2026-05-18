import asyncio

async def fetch_data(id, sleep_time):
    print(f"Coroutine {id} starting to fetch data")
    await asyncio.sleep(sleep_time)
    return {"id":id, "data": f"Sample data from coroutine {id}"}

async def main():
    # Doesn't provide error handling.
    # Alternative of creating incividual tasks and awaiting them separately, we can use asyncio.gather to run multiple coroutines concurrently and gather their results
    results = await asyncio.gather( fetch_data(1, 2), fetch_data(2, 3), fetch_data(3, 1) )

    for result in results:
        print(f"Received result: {result}")


asyncio.run(main())