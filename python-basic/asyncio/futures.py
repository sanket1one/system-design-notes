import asyncio

async def set_future_result(future, value):
    await asyncio.sleep(2)  # Simulate an asynchronous operation
    future.set_result(value)  # Set the result of the future
    await asyncio.sleep(1)  # Simulate some additional work after setting the result
    print(f"Future result set to: {value}")

async def main():
    # Create a future object
    loop = asyncio.get_running_loop() #event loop 
    future = loop.create_future()
 

    # Schedule setting the future's result
    asyncio.create_task(set_future_result(future, "Future result is ready!"))

    result = await future  # Await the future to get its result, not waiting for the coroutine to complete, but waiting for the future to have a result set
    print(f"Received future result: {result}")
    await asyncio.sleep(1)  # Simulate some additional work after receiving the result

asyncio.run(main())
