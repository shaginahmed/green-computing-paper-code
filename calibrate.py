import time
import numpy as np
from numba import njit
import os

# The exact same probe logic as your dispatcher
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

def measure_latency():
    N = 1024
    A = np.random.rand(N, N)
    B = np.random.rand(N, N)
    C = np.zeros((N, N))
    
    # Warmup
    micro_probe_kernel(A, B, C)
    
    print("   -> Measuring...", end="", flush=True)
    latencies = []
    for _ in range(5):
        start = time.time()
        micro_probe_kernel(A, B, C)
        latencies.append((time.time() - start) * 1000)
    
    avg = sum(latencies) / len(latencies)
    print(f" Done. Avg: {avg:.2f} ms")
    return avg

def run_calibration():
    print("\n--- 🛠️  AUTO-CALIBRATION TOOL 🛠️ ---")
    
    print("\nStep 1: Measuring QUIET Baseline...")
    print("        (Ensure 'stress-ng' is NOT running)")
    input("        Press Enter to start measuring...")
    quiet_val = measure_latency()
    
    print("\nStep 2: Measuring NOISY Ceiling...")
    print("        (Please start './noise_maker.sh' in your other terminal NOW)")
    input("        Press Enter AFTER you have started the noise...")
    noisy_val = measure_latency()
    
    if noisy_val <= quiet_val:
        print("\n❌ ERROR: Your 'Noisy' value is lower/equal to 'Quiet'.")
        print("   Did you actually start the noise maker?")
        print("   Did the noise maker time out? (It runs for 60s)")
    else:
        # Calculate the perfect middle point
        threshold = (quiet_val + noisy_val) / 2
        print(f"\n✅ CALIBRATION SUCCESS!")
        print(f"   Quiet Baseline: {quiet_val:.2f} ms")
        print(f"   Noisy Ceiling:  {noisy_val:.2f} ms")
        print("-" * 30)
        print(f"   🎯 YOUR PERFECT THRESHOLD IS: {threshold:.1f}")
        print("-" * 30)
        print(f"   Update your dispatcher.py line to:")
        print(f"   NOISY_THRESHOLD_MS = {threshold:.1f}")

if __name__ == "__main__":
    run_calibration()
