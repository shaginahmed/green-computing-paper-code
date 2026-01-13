import matplotlib.pyplot as plt
import numpy as np
import os

# --- YOUR FINAL RESULTS (From your terminal outputs) ---
# Format: (Workload Name, Naive Time, Green Time)
# We use the "Noisy" times because that's where the battle was won.
workloads = ['Compute\n(Matrix)', 'Memory\n(Image)', 'I/O\n(JSON)']
naive_times = [3.49, 0.29, 5.66]  # The "Bad" times
green_times = [2.79, 0.15, 2.26]  # The "Good" times

# Calculate Speedup %
speedups = [((n - g) / n) * 100 for n, g in zip(naive_times, green_times)]

def create_bar_chart():
    x = np.arange(len(workloads))
    width = 0.35

    fig, ax = plt.subplots(figsize=(10, 6))
    
    # Create Bars
    rects1 = ax.bar(x - width/2, naive_times, width, label='Naive (Standard)', color='#ff6b6b')
    rects2 = ax.bar(x + width/2, green_times, width, label='Green (Adaptive)', color='#51cf66')

    # Styling
    ax.set_ylabel('Execution Time (Seconds)')
    ax.set_title('Impact of "Noisy Neighbor" on Serverless Workloads')
    ax.set_xticks(x)
    ax.set_xticklabels(workloads)
    ax.legend()
    ax.grid(axis='y', linestyle='--', alpha=0.7)

    # Add labels on top of bars
    def autolabel(rects):
        for rect in rects:
            height = rect.get_height()
            ax.annotate(f'{height:.2f}s',
                        xy=(rect.get_x() + rect.get_width() / 2, height),
                        xytext=(0, 3),  # 3 points vertical offset
                        textcoords="offset points",
                        ha='center', va='bottom', fontweight='bold')

    autolabel(rects1)
    autolabel(rects2)

    plt.tight_layout()
    plt.savefig('results_comparison.png')
    print("✅ Created chart: results_comparison.png")

def create_speedup_chart():
    fig, ax = plt.subplots(figsize=(8, 5))
    
    # Create Bars
    colors = ['#339af0', '#fcc419', '#ff922b']
    bars = ax.bar(workloads, speedups, color=colors)

    # Styling
    ax.set_ylabel('Performance Gain (%)')
    ax.set_title('Efficiency Gains from Adaptive Green Execution')
    ax.set_ylim(0, 100) # Scale from 0 to 100%

    # Add percentage labels
    for bar in bars:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height + 1,
                f'+{height:.1f}%',
                ha='center', va='bottom', fontsize=12, fontweight='bold')

    plt.tight_layout()
    plt.savefig('results_speedup.png')
    print("✅ Created chart: results_speedup.png")

if __name__ == "__main__":
    # Ensure matplotlib doesn't try to open a window (headless mode)
    plt.switch_backend('Agg') 
    
    print("📊 GENERATING GRAPHS...")
    create_bar_chart()
    create_speedup_chart()
    print("🚀 Done! Images saved.")
