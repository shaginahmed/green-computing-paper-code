import time
import json
import os
import numpy as np
from numba import njit

# --- 1. THE SENSOR ---
@njit(fastmath=True)
def micro_probe_kernel(A, B, C):
    N = 1024
    LIMIT_ROWS = 48
    for i in range(LIMIT_ROWS):
        for j in range(N):
            sum_val = 0.0
            for k in range(N):
                sum_val += A[i, k] * B[k, j]
            C[i, j] = sum_val

def check_noise_level():
    N = 1024
    A = np.random.rand(N, N); B = np.random.rand(N, N); C = np.zeros((N, N))
    micro_probe_kernel(A, B, C)
    latencies = []
    for _ in range(3):
        start = time.time()
        micro_probe_kernel(A, B, C)
        latencies.append((time.time() - start) * 1000)
    return min(latencies)

# --- 2. THE WORKLOADS ---
def parse_naive(filename):
    data = []
    with open(filename, "r") as f:
        lines = f.readlines()
        for line in lines:
            data.append(json.loads(line))
    return len(data)

def parse_green(filename):
    count = 0
    with open(filename, "r") as f:
        for line in f:
            obj = json.loads(line)
            count += 1
    return count

# --- 3. THE DISPATCHER ---
def run_task():
    FILE_NAME = "large_test_logs.jsonl"
    if not os.path.exists(FILE_NAME):
        # Generate dummy data if missing
        with open(FILE_NAME, "w") as f:
            for i in range(200000):
                f.write(json.dumps({"id": i, "msg": "test_log_entry_for_ieee_research"}) + "\n")

    latency = check_noise_level()
    # Using your calibrated threshold
    THRESHOLD = 390.5
    
    if latency > THRESHOLD:
        start = time.time()
        parse_green(FILE_NAME)
        end = time.time()
        print(f"🏁 Task Completed in {end - start:.4f} seconds (Mode: GREEN)")
    else:
        start = time.time()
        parse_naive(FILE_NAME)
        end = time.time()
        print(f"🏁 Task Completed in {end - start:.4f} seconds (Mode: NAIVE)")

if __name__ == "__main__":
    run_task()
