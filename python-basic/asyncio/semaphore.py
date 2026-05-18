import asyncio
from functools import wraps
from textwrap import wrap
import time

async def access_resource(semaphore,  resource_id):
    async with semaphore:
        # Simulate accessing a limited resource
        print(f"Accessing resource {resource_id}")
        await asyncio.sleep(1) # Simulate work with the resource
        print(f"Releasing resource {resource_id}")


# allows multiple coroutines to access a shared resource concurrently, 
# but limits the number of concurrent accesses to a specified value.
#  In this example, we create a semaphore with a limit of 2,
# meaning that only 2 coroutines can access the resource at the same time. 
# The other coroutines will wait until one of the currently accessing coroutines releases the resource before they can proceed.
async def main():
    semaphore = asyncio.Semaphore(2)  # Limit to 2 concurrent accesses
    tasks = [access_resource(semaphore, i) for i in range(5)]
    await asyncio.gather(*tasks)

asyncio.run(main())


def throttle(seconds):
    def decorator(func):
        last_called = 0.0

        @wrap(func)
        def wrapper(*args, **kwargs):
            nonlocal last_called
            current_time = time.time()
            if current_time - last_called >= seconds:
                last_called = current_time
                return func(*args, **kwargs)
            else:
                # skip
                print(f"Throttled: {func.__name__} called too soon, skipping execution.")
                return None
        return wrapper
    return decorator

@throttle(2)
def my_function():
    print("Function executed")