import pandas as pd
import numpy as np

# Load the data
df = pd.read_csv('processed_data/cpcl_webapp_data_fixed.csv')

# Analyze luas_lahan_ha distribution
print("=" * 60)
print("ANALISIS DISTRIBUSI LUAS LAHAN (Ha)")
print("=" * 60)

print("\nStatistik Dasar:")
print(f"Min: {df['luas_lahan_ha'].min()} Ha")
print(f"Max: {df['luas_lahan_ha'].max()} Ha")
print(f"Mean: {df['luas_lahan_ha'].mean():.2f} Ha")
print(f"Median: {df['luas_lahan_ha'].median()} Ha")
print(f"Std Dev: {df['luas_lahan_ha'].std():.2f} Ha")

print("\nDistribusi Frekuensi:")
luas_counts = df['luas_lahan_ha'].value_counts().sort_index()
for luas, count in luas_counts.items():
    pct = (count / len(df)) * 100
    print(f"{luas:6.1f} Ha: {count:5d} kelompok ({pct:5.2f}%)")

print("\nPersentil:")
for p in [10, 25, 50, 75, 90, 95, 99]:
    val = df['luas_lahan_ha'].quantile(p/100)
    print(f"P{p:2d}: {val:6.1f} Ha")

print("\nRange grouping untuk scaling:")
print("Luas < 5 Ha:", len(df[df['luas_lahan_ha'] < 5]))
print("Luas 5-10 Ha:", len(df[(df['luas_lahan_ha'] >= 5) & (df['luas_lahan_ha'] < 10)]))
print("Luas 10-15 Ha:", len(df[(df['luas_lahan_ha'] >= 10) & (df['luas_lahan_ha'] < 15)]))
print("Luas 15-20 Ha:", len(df[(df['luas_lahan_ha'] >= 15) & (df['luas_lahan_ha'] < 20)]))
print("Luas 20-30 Ha:", len(df[(df['luas_lahan_ha'] >= 20) & (df['luas_lahan_ha'] < 30)]))
print("Luas >= 30 Ha:", len(df[df['luas_lahan_ha'] >= 30]))

print("\n" + "=" * 60)
print("REKOMENDASI SKALA RADIUS (pixel)")
print("=" * 60)
print("\nFormula: sqrt(luas_ha) * scale_factor")
print("Dengan scale_factor yang optimal untuk visualisasi\n")

# Calculate recommended scaling
scale_factor = 2.5  # Adjust this for visual preference

print("Rekomendasi dengan sqrt scaling (visual proportional):")
for luas in [1, 3, 5, 7, 10, 12, 15, 20, 25, 30, 40, 50]:
    radius = np.sqrt(luas) * scale_factor
    area_visual = np.pi * (radius ** 2)
    print(f"Luas {luas:3.0f} Ha → radius {radius:4.1f}px (area visual: {area_visual:6.0f}px²)")
