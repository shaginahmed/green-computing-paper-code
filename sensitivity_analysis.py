import subprocess
import time
import csv
import numpy as np

# CONFIGURATION
# 0 = No Noise, 6 = Full core saturation on Ryzen 5 8600G
NOISE_LEVELS = [0, 1, 2, 3, 4, 5, 6] 
TRIALS = 3  # Run 3 times at each level for an average

def run_kernel(mode):
    # We will use the Image Convolution kernels as they show the most sensitivity
    # Mode can be 'NAIVE' or 'GREEN'
    from image_benchmark import filter_vertical_naive, filter_vertical_green
    import numpy as np
    
    H, W = 2160, 3840
    image = np.random.rand(H, W).astype(np.float32)
    out = np.zeros_like(image)
    
    start = time.time()
    if mode == 'NAIVE':
        filter_vertical_naive(image, out)
    else:
        filter_vertical_green(image, out)
    return time.time() - start

def main():
    print("🔬 STARTING SENSITIVITY ANALYSIS (The X-Factor)...")
    results = []

    for level in NOISE_LEVELS:
        print(f"\n🔥 Level {level}: Saturating {level} cores...")
        
        # Start noise
        if level > 0:
            noise_proc = subprocess.Popen(
                ["stress-ng", "--stream", str(level), "--timeout", "60s"],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
            )
            time.sleep(2) # Let noise stabilize

        naive_runs = []
        green_runs = []
        
        for _ in range(TRIALS):
            naive_runs.append(run_kernel('NAIVE'))
            green_runs.append(run_kernel('GREEN'))
        
        # Cleanup noise
        if level > 0:
            noise_proc.terminate()
            subprocess.run(["pkill", "-9", "stress-ng"])
        
        results.append({
            'level': level,
            'naive_avg': np.mean(naive_runs),
            'green_avg': np.mean(green_runs)
        })
        print(f"   -> Naive: {np.mean(naive_runs):.4f}s | Green: {np.mean(green_runs):.4f}s")

    # Save to CSV
    with open('sensitivity_results.csv', 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['level', 'naive_avg', 'green_avg'])
        writer.writeheader()
        writer.writerows(results)
    print("\n✅ Data saved to sensitivity_results.csv")

if __name__ == "__main__":
    main()
