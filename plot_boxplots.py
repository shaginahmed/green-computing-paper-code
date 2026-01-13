import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

def create_plot():
    try:
        q = pd.read_csv('quiet_results.csv')
        n = pd.read_csv('noisy_results.csv')
    except:
        print("CSV files missing!")
        return

    q['Environment'] = 'Quiet'
    n['Environment'] = 'Noisy'
    
    # Filter out errors
    n = n[n['Execution_Time_Sec'] > 0]
    
    df = pd.concat([q, n])
    
    plt.figure(figsize=(12, 6))
    sns.set_style("whitegrid")
    
    ax = sns.boxplot(x='Workload', y='Execution_Time_Sec', hue='Environment', data=df, palette='Set2')
    
    plt.title('Performance Stability: Quiet vs. Noisy Environments', fontsize=14)
    plt.ylabel('Execution Time (Seconds)', fontsize=12)
    plt.xlabel('Workload', fontsize=12)
    
    plt.savefig('performance_variance.png')
    print("✅ Created: performance_variance.png")

if __name__ == "__main__":
    plt.switch_backend('Agg')
    create_plot()
