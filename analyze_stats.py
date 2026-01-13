import pandas as pd
import numpy as np
from scipy import stats

def analyze():
    try:
        quiet = pd.read_csv('quiet_results.csv')
        noisy = pd.read_csv('noisy_results.csv')
    except:
        print("Error: CSV files not found!")
        return

    # Data Cleaning: Remove negative errors and 0s
    noisy = noisy[noisy['Execution_Time_Sec'] > 0]
    
    workloads = quiet['Workload'].unique()
    
    print("\n" + "="*70)
    print(f"{'Workload':<20} | {'Quiet (Avg)':<10} | {'Noisy (Avg)':<10} | {'P-Value':<10}")
    print("-" * 70)
    
    for wl in workloads:
        q_data = quiet[quiet['Workload'] == wl]['Execution_Time_Sec']
        n_data = noisy[noisy['Workload'] == wl]['Execution_Time_Sec']
        
        q_mu, n_mu = q_data.mean(), n_data.mean()
        
        # Calculate P-Value (Independent T-Test)
        # H0: There is no difference between environments.
        t_stat, p_val = stats.ttest_ind(q_data, n_data)
        
        # IEEE Standard: p < 0.05 is significant
        status = "✅ SIGNIFICANT" if p_val < 0.05 else "❌ NOT SIGNIFICANT"
        
        print(f"{wl:<20} | {q_mu:>9.3f}s | {n_mu:>10.3f}s | {p_val:>8.4f} ({status})")

    print("="*70)
    print("Note: Significant p-values prove the system is reacting to interference.")

if __name__ == "__main__":
    analyze()
