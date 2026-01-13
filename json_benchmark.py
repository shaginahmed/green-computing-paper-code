import time
import json
import os
import gc

# --- CONFIG ---
FILE_NAME = "large_test_logs.jsonl"
NUM_LINES = 300_000  # Generates approx 50-100MB of data

def generate_data():
    print(f"📄 GENERATING DATA: {NUM_LINES} log entries...")
    with open(FILE_NAME, "w") as f:
        for i in range(NUM_LINES):
            # Simulate a realistic cloud log entry
            record = {
                "id": i,
                "timestamp": time.time(),
                "service": "user-auth-service-v2",
                "level": "INFO",
                "message": f"User {i} performed action login_attempt from IP 192.168.1.{i%255}",
                "metadata": {"latency": i % 100, "region": "us-east-1"}
            }
            f.write(json.dumps(record) + "\n")
    size_mb = os.path.getsize(FILE_NAME) / (1024 * 1024)
    print(f"   -> File Size: {size_mb:.2f} MB")

# --- STRATEGY A: NAIVE (Load-All) ---
# Loads the entire file into RAM at once.
# Massive pressure on Memory Allocator & GC.
def parse_naive():
    data = []
    with open(FILE_NAME, "r") as f:
        # STEP 1: Read all lines into memory (Big String Alloc)
        lines = f.readlines()
        # STEP 2: Parse all lines (Big Object Alloc)
        for line in lines:
            data.append(json.loads(line))
    return len(data)

# --- STRATEGY B: GREEN (Streaming) ---
# Reads one line, processes it, discards it.
# Keeps memory usage flat and cache-friendly.
def parse_green():
    count = 0
    with open(FILE_NAME, "r") as f:
        # STEP 1: Iterator (Lazy Loading)
        for line in f:
            # STEP 2: Parse & Discard
            obj = json.loads(line)
            count += 1
    return count

def run_benchmark():
    # 1. Setup
    if not os.path.exists(FILE_NAME):
        generate_data()
    
    # Force Garbage Collection to ensure fair start
    gc.collect()

    print("\n📊 RUNNING WORKLOAD 3: JSON LOG PARSING")
    print("   (Simulating Allocator Contention)")

    # 2. Run NAIVE
    start = time.time()
    count = parse_naive()
    t_naive = time.time() - start
    print(f"   -> NAIVE Time: {t_naive:.4f} s (Processed {count} records)")
    
    gc.collect() # Clean up the massive mess Naive made

    # 3. Run GREEN
    start = time.time()
    count = parse_green()
    t_green = time.time() - start
    print(f"   -> GREEN Time: {t_green:.4f} s (Processed {count} records)")
    
    # 4. Results
    print("-" * 30)
    if t_green < t_naive:
        diff = t_naive - t_green
        pct = (diff / t_naive) * 100
        print(f"✅ GREEN WINS! Speedup: {pct:.1f}%")
    else:
        print(f"❌ NAIVE WINS! (Green Overhead: {t_green - t_naive:.4f}s)")

if __name__ == "__main__":
    run_benchmark()
