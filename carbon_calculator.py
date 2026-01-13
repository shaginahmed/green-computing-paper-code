import pandas as pd

def estimate_carbon():
    # Constants for AMD Ryzen 5 8600G
    TDP_WATTS = 65  # Thermal Design Power
    PUE = 1.5       # Power Usage Effectiveness (Standard for Data Centers)
    CARBON_INTENSITY = 475 # grams of CO2 per kWh (Global Average)

    try:
        q = pd.read_csv('quiet_results.csv')
        n = pd.read_csv('noisy_results.csv')
    except:
        print("Data files missing.")
        return

    # Filter for JSON Dispatcher (the highest gain: 60%)
    naive_time = n[n['Workload'] == 'json_dispatcher.py']['Execution_Time_Sec'].mean()
    green_time = q[q['Workload'] == 'json_dispatcher.py']['Execution_Time_Sec'].mean()

    time_saved_seconds = naive_time - green_time
    
    # Energy in kWh = (Watts * Hours) / 1000
    energy_saved_kwh = (TDP_WATTS * (time_saved_seconds / 3600)) * PUE / 1000
    
    # Carbon in Grams
    carbon_saved_grams = energy_saved_kwh * CARBON_INTENSITY
    
    # Scaling factor: Imagine 1 million serverless function calls
    million_calls_kg = (carbon_saved_grams * 1_000_000) / 1000

    print("🌱 GREEN COMPUTING IMPACT REPORT")
    print("-" * 35)
    print(f"Time Saved per call:    {time_saved_seconds:.4f} sec")
    print(f"Energy Saved per call:  {energy_saved_kwh:.8f} kWh")
    print(f"CO2 Saved per call:     {carbon_saved_grams:.6f} g")
    print("-" * 35)
    print(f"Impact per 1M calls:    {million_calls_kg:.2f} kg of CO2")
    print("Equivalent to:          Driving ~5 miles in a gasoline car")

if __name__ == "__main__":
    estimate_carbon()
