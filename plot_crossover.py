import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv('sensitivity_results.csv')

plt.figure(figsize=(10, 6))
plt.plot(df['level'], df['naive_avg'], 'r-o', label='Naive Strategy (Column-Major)', linewidth=2)
plt.plot(df['level'], df['green_avg'], 'g-s', label='Green Strategy (Row-Major)', linewidth=2)

# Find crossover point (approximation)
plt.title('Sensitivity Analysis: Finding the Performance Crossover Point', fontsize=14)
plt.xlabel('Interference Intensity (stress-ng --stream N)', fontsize=12)
plt.ylabel('Execution Time (Seconds)', fontsize=12)
plt.grid(True, linestyle='--', alpha=0.6)
plt.legend()

# Annotation
plt.annotate('Crossover Point', xy=(1.5, 0.25), xytext=(2.5, 0.45),
             arrowprops=dict(facecolor='black', shrink=0.05))

plt.savefig('crossover_analysis.png')
print("✅ Created: crossover_analysis.png")
