import multiprocessing
import time

counter = multiprocessing.Value('l', 0)
lock = multiprocessing.Lock()


def increment(start: int, count: int, shared_counter: multiprocessing.Value, lock: multiprocessing.Lock):
    local_count = 0
    for _ in range(count):
        local_count += 1

    with lock:
        shared_counter.value += local_count


if __name__ == "__main__":
    processes = []
    increments_per_process = 10_000_000
    num_processes = 5

    start_time = time.time()

    for _ in range(num_processes):
        p = multiprocessing.Process(
            target=increment,
            args=(0, increments_per_process, counter, lock),
        )
        processes.append(p)
        p.start()

    for p in processes:
        p.join()

    end_time = time.time()
    print(f"Multiprocessing counter: {counter.value}")
    print(f"Time taken: {end_time - start_time:.2f} seconds")
