import time

counter = 0

def increment():
    global counter
    for _ in range(10000000):
        counter += 1

start_time = time.time()
increment()
end_time = time.time()

print(f"Single-threaded counter: {counter}")
print(f"Time taken: {end_time - start_time:.2f} seconds")