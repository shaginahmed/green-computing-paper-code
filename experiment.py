import time
import numpy as np
from numba import njit

# --- THE KERNEL ---
# @njit compiles this to machine code so we see real hardware effects
@njit(fastmath=True)
def matrix_mul_tiled(A, B, C, N, tile_size):
    # Iterate over the matrix in "tiles" (blocks)
    for i in range(0, N, tile_size):
        for j in range(0, N, tile_size):
            for k in range(0, N, tile_size):
                # Process the mini-block
                for ii in range(i, min(i + tile_size, N)):
                    for jj in range(j, min(j + tile_size, N)):
                        sum_val = 0.0
                        for kk in range(k, min(k + tile_size, N)):
                            sum_val += A[ii, kk] * B[kk, jj]
                        C[ii, jj] += sum_val

# --- THE BENCHMARK RUNNER ---
def run_test(name, N, tile_size):
    print(f"Running {name} (Tile={tile_size})...")
    
    A = np.random.rand(N, N)
    B = np.random.rand(N, N)
    C = np.zeros((N, N))
    
    # Warmup (compiles the code)
    matrix_mul_tiled(A, B, C, N, tile_size)
    
    # Real measurement
    start = time.time()
    matrix_mul_tiled(A, B, C, N, tile_size)
    end = time.time()
    
    duration = end - start
    print(f" -> Execution Time: {duration:.4f} seconds")
    return duration

if __name__ == "__main__":
    MATRIX_SIZE = 1024
    
    print(f"\n--- EXPERIMENT START (Matrix: {MATRIX_SIZE}x{MATRIX_SIZE}) ---")
    
    # 1. AGGRESSIVE (Big Tiles) - Good for Quiet, Bad for Noisy
    t_agg = run_test("AGGRESSIVE", MATRIX_SIZE, 64)
    
    # 2. DEFENSIVE (Small Tiles) - Safer for Noisy
    t_def = run_test("DEFENSIVE ", MATRIX_SIZE, 16)
    
    print("-" * 30)
    if t_agg < t_def:
        print(f"🏆 WINNER: AGGRESSIVE (Tile 64) is faster by {t_def - t_agg:.4f}s")
    else:
        print(f"🏆 WINNER: DEFENSIVE (Tile 16) is faster by {t_agg - t_def:.4f}s")
