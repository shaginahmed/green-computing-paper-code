#!/bin/bash
echo "🔥 STARTING PERSISTENT BANDWIDTH ATTACK..."
echo "    The bus will stay flooded until you stop this script."
echo "    (Press Ctrl+C or run 'pkill -9 stress-ng' when done)"

# Removed --timeout so it runs forever
# Using --stream 2 to saturate the AMD Ryzen 8600G memory bus
stress-ng --stream 2 --metrics-brief
