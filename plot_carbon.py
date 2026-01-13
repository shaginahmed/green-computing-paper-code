import matplotlib.pyplot as plt

labels = ['Standard (Naive)', 'Adaptive (Green)']
co2_values = [7.25, 2.90] # Estimated kg per 1M calls

plt.figure(figsize=(8, 5))
colors = ['#ff9999', '#66bb6a']
plt.bar(labels, co2_values, color=colors, width=0.6)

plt.title('Carbon Footprint per 1 Million Invocations', fontsize=14)
plt.ylabel('kg of CO2 equivalent', fontsize=12)
plt.grid(axis='y', linestyle='--', alpha=0.7)

# Add value labels
for i, v in enumerate(co2_values):
    plt.text(i, v + 0.1, f"{v} kg", ha='center', fontweight='bold')

plt.savefig('carbon_impact.png')
print("✅ Created: carbon_impact.png")
