import asyncio



"""
# Coroutine in Python

#couroutine function
async def main():
    print("Start of main coroutine")

# main() -> Coroutine object

# Run the main coroutine
asyncio.run(main())

"""

# Define a coroutine function that simulates an time-consuming task
async def fetch_data(delay):
    print("Fetching data...")
    await asyncio.sleep(delay) # simulate an I/O-bound operation
    print("Data fetched!")
    return {"data": "Sample data"}

# Define another coroutine that calls the first coroutine
async def main():
    print("Starting main coroutine")
    task = fetch_data(2)

    # Await the fetch_data coroutine, pausing execution of main until fetch_data is complete
    data = await task
    print(f"Received data: {data}")
    print("End of main coroutine")

asyncio.run(main())