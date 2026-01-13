import time
import numpy as np
from numba import njit

# --- 1. THE SLICED PROBE (Smart Sensor) ---
# This runs the EXACT same logic as the main task (N=1024),
# but stops after 'limit_rows'. This forces the CPU to access 
# the large memory arrays (detecting bandwidth noise) without 
# waiting for the full calculation.
@njit(fastmath=True)
def micro_probe_kernel(A, B, C):
    N = 1024
    LIMIT_ROWS = 48  # Only calculate the first ~5% of the matrix
    
    for i in range(LIMIT_ROWS):
        for j in range(N):
            sum_val = 0.0
            # This inner loop accesses B column-wise, which is 
            # very sensitive to Cache/RAM latency
            for k in range(N):
                sum_val += A[i, k] * B[k, j]
            C[i, j] = sum_val

def check_noise_level():
    N = 1024
    A = np.random.rand(N, N)
    B = np.random.rand(N, N)
    C = np.zeros((N, N))
    
    # Warmup
    micro_probe_kernel(A, B, C)
    
    # --- ROBUST SENSING ---
    # Run the probe 3 times and take the MINIMUM latency.
    # This filters out random OS jitter. If there is a real
    # Noisy Neighbor, ALL 3 runs will be slow.
    latencies = []
    for _ in range(3):
        start = time.time()
        micro_probe_kernel(A, B, C)
        latencies.append((time.time() - start) * 1000)
    
    # Use the fastest run as the true signal
    best_latency = min(latencies)
    return best_latency

# --- 2. THE WORKLOADS ---
@njit(fastmath=True)
def matrix_mul_tiled(A, B, C, N, tile_size):
    for i in range(0, N, tile_size):
        for j in range(0, N, tile_size):
            for k in range(0, N, tile_size):
                for ii in range(i, min(i + tile_size, N)):
                    for jj in range(j, min(j + tile_size, N)):
                        sum_val = 0.0
                        for kk in range(k, min(k + tile_size, N)):
                            sum_val += A[ii, kk] * B[kk, jj]
                        C[ii, jj] += sum_val

# --- 3. THE DISPATCHER ---
def run_adaptive_task():
    print("🤖 DISPATCHER: Sensing Memory Bandwidth (Slice Probe)...")
    
    # --- LOGIC ---
    # Based on math: 
    # Quiet Task = 1.5s -> Probe (5%) should be ~75ms
    # Noisy Task = 3.5s -> Probe (5%) should be ~175ms
    # Safe Threshold = 120ms
    NOISY_THRESHOLD_MS = 390.5 
    
    latency = check_noise_level()
    print(f"   -> Probe Latency: {latency:.4f} ms")
    
    N = 1024
    A = np.random.rand(N, N)
    B = np.random.rand(N, N)
    C = np.zeros((N, N))
    
    if latency > NOISY_THRESHOLD_MS:
        print("   -> ⚠️  High Noise Detected! Switching to DEFENSIVE (Tile 16)")
        chosen_tile = 16
    else:
        print("   -> ✅  Quiet Environment. Switching to AGGRESSIVE (Tile 64)")
        chosen_tile = 64
        
    start = time.time()
    matrix_mul_tiled(A, B, C, N, chosen_tile)
    end = time.time()
    
    print(f"🏁 Task Completed in {end - start:.4f} seconds")

if __name__ == "__main__":
    run_adaptive_task()
