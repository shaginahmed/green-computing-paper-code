import time
import numpy as np
from numba import njit

# --- 1. THE SENSOR (Reuse your calibrated logic) ---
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
    A = np.random.rand(N, N)
    B = np.random.rand(N, N)
    C = np.zeros((N, N))
    
    micro_probe_kernel(A, B, C) # Warmup
    
    # "Minimum Filter" - Take best of 3 to avoid false alarms
    latencies = []
    for _ in range(3):
        start = time.time()
        micro_probe_kernel(A, B, C)
        latencies.append((time.time() - start) * 1000)
    return min(latencies)

# --- 2. THE IMAGE WORKLOADS ---

# STRATEGY A: NAIVE (Aggressive)
# Processes the entire image row-by-row without blocking.
# Vulnerable to L3 Cache evictions because the image is huge (4K resolution).
@njit(fastmath=True)
def convolution_naive(image, kernel, out):
    rows, cols = image.shape
    k_rows, k_cols = kernel.shape
    k_r_mid = k_rows // 2
    k_c_mid = k_cols // 2
    
    for r in range(k_r_mid, rows - k_r_mid):
        for c in range(k_c_mid, cols - k_c_mid):
            val = 0.0
            for i in range(k_rows):
                for j in range(k_cols):
                    val += image[r - k_r_mid + i, c - k_c_mid + j] * kernel[i, j]
            out[r, c] = val

# STRATEGY B: GREEN (Defensive / Line Buffered)
# Processes the image in small "tiles" (64x64 blocks).
# This keeps the active pixels inside the L1/L2 cache, hiding them from the noisy neighbor.
@njit(fastmath=True)
def convolution_tiled(image, kernel, out):
    rows, cols = image.shape
    k_rows, k_cols = kernel.shape
    k_r_mid = k_rows // 2
    k_c_mid = k_cols // 2
    
    TILE_SIZE = 32 # Small tile to hide in L1 Cache
    
    for r_tile in range(k_r_mid, rows - k_r_mid, TILE_SIZE):
        for c_tile in range(k_c_mid, cols - k_c_mid, TILE_SIZE):
            
            # Process one tiny block
            r_limit = min(r_tile + TILE_SIZE, rows - k_r_mid)
            c_limit = min(c_tile + TILE_SIZE, cols - k_c_mid)
            
            for r in range(r_tile, r_limit):
                for c in range(c_tile, c_limit):
                    val = 0.0
                    for i in range(k_rows):
                        for j in range(k_cols):
                            val += image[r - k_r_mid + i, c - k_c_mid + j] * kernel[i, j]
                    out[r, c] = val

# --- 3. THE DISPATCHER ---
def run_image_task():
    print("📸 IMAGE TASK: Sensing environment...")
    
    # --- CONFIG ---
    # Use the threshold you found in the last step!
    NOISE_THRESHOLD_MS = 390.5
    
    latency = check_noise_level()
    print(f"   -> Probe Latency: {latency:.4f} ms")
    
    # Create a Fake 4K Image (3840 x 2160)
    # This is ~64MB of data, way bigger than L3 cache.
    H, W = 2160, 3840
    image = np.random.rand(H, W).astype(np.float32)
    kernel = np.ones((5, 5), dtype=np.float32) / 25.0
    out = np.zeros_like(image)
    
    # Warmup both functions
    print("   -> Warming up kernels...")
    # Run on a tiny slice just to compile
    convolution_naive(image[:100, :100], kernel, out[:100, :100])
    convolution_tiled(image[:100, :100], kernel, out[:100, :100])
    
    # DECISION
    if latency > NOISE_THRESHOLD_MS:
        print("   -> ⚠️  High Noise! Switching to GREEN (Tiled/Buffered)")
        strategy = convolution_tiled
        name = "GREEN"
    else:
        print("   -> ✅  Quiet. Switching to NAIVE (Aggressive)")
        strategy = convolution_naive
        name = "NAIVE"
        
    start = time.time()
    strategy(image, kernel, out)
    end = time.time()
    
    print(f"🏁 {name} Task Completed in {end - start:.4f} seconds")

if __name__ == "__main__":
    run_image_task()
