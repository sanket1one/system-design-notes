"""
import threading
import time

counter = 0
counter_lock = threading.Lock()

def increment():
    global counter
    for _ in range(10000000):
        with counter_lock:
            counter += 1

start_time = time.time()
threads = [threading.Thread(target=increment) for _ in range(5)]

for t in threads:
    t.start()

for t in threads:
    t.join()

end_time = time.time()

print(f"Multi-threaded counter: {counter}")
print(f"Time taken: {end_time - start_time:.2f} seconds")
"""

import threading
import time
from concurrent.futures import ThreadPoolExecutor

# A simulated I/O-bound task (e.g., an API request)
def fetch_data(site_id):
    print(f"  [Task {site_id}] Starting download...")
    time.sleep(2)  # Simulate network latency
    print(f"  [Task {site_id}] Download complete!")
    return f"Data from site {site_id}"

# --- 1. The Modern Way: Using ThreadPoolExecutor ---
def run_with_executor():
    print("--- Starting ThreadPoolExecutor ---")
    start_time = time.time()
    
    # Max_workers defines how many threads run at once
    with ThreadPoolExecutor(max_workers=5) as executor:
        # map() handles starting threads and gathering results in order
        results = list(executor.map(fetch_data, range(1, 6)))
    
    end_time = time.time()
    print(f"Results: {results}")
    print(f"Total time with threads: {end_time - start_time:.2f} seconds")

# --- 2. The Manual Way: Using threading.Thread ---
def run_manually():
    print("\n--- Starting Manual Threads ---")
    threads = []
    for i in range(1, 6):
        t = threading.Thread(target=fetch_data, args=(i,))
        threads.append(t)
        t.start()

    # Wait for all threads to finish before moving on
    for t in threads:
        t.join()
    print("All manual threads finished.")

if __name__ == "__main__":
    run_with_executor()