import subprocess
import time
import csv

TESTS_PER_WORKLOAD = 10
# Updated file list
WORKLOADS = ["dispatcher.py", "image_dispatcher.py", "json_dispatcher.py"]

def run_test(script_name):
    result = subprocess.run(["python", script_name], capture_output=True, text=True)
    for line in result.stdout.split('\n'):
        # Looking for our standard flag
        if "Task Completed in" in line:
            return float(line.split("in")[1].split("seconds")[0].strip())
    return None

def collect():
    print("📊 DATA COLLECTION STARTING...")
    with open('ieee_results.csv', 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(["Workload", "Run_ID", "Execution_Time_Sec"])
        for script in WORKLOADS:
            print(f"\n🚀 Testing: {script}")
            for i in range(TESTS_PER_WORKLOAD):
                t = run_test(script)
                if t is not None:
                    writer.writerow([script, i+1, t])
                    print(f"   Run {i+1}: {t:.4f}s")
                else:
                    print(f"   Run {i+1}: FAILED (Check script output)")
                time.sleep(0.5)

if __name__ == "__main__":
    collect()
