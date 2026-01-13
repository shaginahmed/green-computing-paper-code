import time
import numpy as np
from numba import njit

# --- STRATEGY A: NAIVE (Column-Major / Stride Access) ---
# This simulates a developer iterating "x, y" instead of "y, x".
# It jumps through memory, causing massive Cache Misses.
# The "Stream" noise attacker will destroy this function.
@njit(fastmath=True)
def filter_vertical_naive(image, out):
    rows, cols = image.shape
    # Iterate Columns first (BAD for CPU cache)
    for c in range(1, cols - 1):
        for r in range(1, rows - 1):
            # Simple Vertical Edge Detection
            top = image[r-1, c]
            bottom = image[r+1, c]
            out[r, c] = (top - bottom)

# --- STRATEGY B: GREEN (Row-Major / Sequential Access) ---
# This performs the EXACT same math, but iterates Rows first.
# It accesses memory linearly, so the Hardware Prefetcher can 
# fight the noisy neighbor.
@njit(fastmath=True)
def filter_vertical_green(image, out):
    rows, cols = image.shape
    # Iterate Rows first (GOOD for CPU cache)
    for r in range(1, rows - 1):
        for c in range(1, cols - 1):
            top = image[r-1, c]
            bottom = image[r+1, c]
            out[r, c] = (top - bottom)

def run_benchmark():
    print("📸 RUNNING A/B TEST (Vertical Stride Challenge)...")
    
    # Setup Data (4K Image)
    H, W = 2160, 3840
    image = np.random.rand(H, W).astype(np.float32)
    out = np.zeros_like(image)
    
    # Warmup
    filter_vertical_naive(image[:100,:100], out[:100,:100])
    filter_vertical_green(image[:100,:100], out[:100,:100])
    
    # 1. Run NAIVE (Column-Major)
    start = time.time()
    filter_vertical_naive(image, out)
    t_naive = time.time() - start
    print(f"   -> NAIVE Time: {t_naive:.4f} s")
    
    # 2. Run GREEN (Row-Major)
    start = time.time()
    filter_vertical_green(image, out)
    t_green = time.time() - start
    print(f"   -> GREEN Time: {t_green:.4f} s")
    
    print("-" * 30)
    if t_green < t_naive:
        diff = t_naive - t_green
        pct = (diff / t_naive) * 100
        print(f"✅ GREEN WINS! Speedup: {pct:.1f}% (Saved {diff:.4f}s)")
    else:
        print(f"❌ NAIVE WINS! (Green Overhead: {t_green - t_naive:.4f}s)")

if __name__ == "__main__":
    run_benchmark()
