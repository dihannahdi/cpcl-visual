"""
ROOT CAUSE ANALYSIS - Why are points scattered across Indonesia?
"""
import pandas as pd
import numpy as np

# Load original data
df_orig = pd.read_csv('D:/CPCL/processed_data/cpcl_webapp_data.csv')

print('=' * 80)
print('ROOT CAUSE ANALYSIS - SCATTERED COORDINATES')
print('=' * 80)

# Indonesia & West Java bounds
INDONESIA_LAT_MIN, INDONESIA_LAT_MAX = -11, 11
INDONESIA_LON_MIN, INDONESIA_LON_MAX = 95, 141
JABAR_LAT_MIN, JABAR_LAT_MAX = -8.5, -5.5
JABAR_LON_MIN, JABAR_LON_MAX = 105.0, 109.0

print(f"\nTotal records: {len(df_orig)}")

# Check for suspicious coordinates
suspicious = df_orig[
    (df_orig['latitude'].notna()) & 
    (df_orig['longitude'].notna()) &
    ((df_orig['latitude'] < JABAR_LAT_MIN) | 
     (df_orig['latitude'] > JABAR_LAT_MAX) | 
     (df_orig['longitude'] < JABAR_LON_MIN) | 
     (df_orig['longitude'] > JABAR_LON_MAX))
]

print(f"\n🚨 Records with coordinates OUTSIDE West Java: {len(suspicious)}")
print(f"   Percentage: {100*len(suspicious)/len(df_orig):.1f}%")

# Analyze patterns
print(f"\n📊 SUSPICIOUS COORDINATE PATTERNS:")

# Pattern 1: Exactly -7.0 or 7.0 latitude
exact_7 = df_orig[(df_orig['latitude'] == -7.0) | (df_orig['latitude'] == 7.0)]
print(f"  Exactly lat=-7.0 or 7.0: {len(exact_7)} records")

# Pattern 2: Exactly 108.0 longitude
exact_108 = df_orig[df_orig['longitude'] == 108.0]
print(f"  Exactly lon=108.0: {len(exact_108)} records")

# Pattern 3: Longitude outside Jabar range
lon_outside = df_orig[
    (df_orig['longitude'].notna()) & 
    ((df_orig['longitude'] < JABAR_LON_MIN) | (df_orig['longitude'] > JABAR_LON_MAX))
]
print(f"  Longitude outside Jabar (105-109): {len(lon_outside)} records")

# Pattern 4: Latitude outside Jabar range  
lat_outside = df_orig[
    (df_orig['latitude'].notna()) & 
    ((df_orig['latitude'] < JABAR_LAT_MIN) | (df_orig['latitude'] > JABAR_LAT_MAX))
]
print(f"  Latitude outside Jabar (-8.5 to -5.5): {len(lat_outside)} records")

# Show examples of bad coordinates
print(f"\n📋 SAMPLE BAD COORDINATES FROM ORIGINAL DATA:")
print(f"{'Kelompok Tani':<35} {'Kabupaten':<25} {'Lat':>10} {'Lon':>10}")
print("-" * 90)

for _, row in suspicious.head(20).iterrows():
    print(f"{str(row['kelompok_tani'])[:34]:<35} {str(row['kabupaten'])[:24]:<25} {row['latitude']:>10.4f} {row['longitude']:>10.4f}")

# Check specific outliers
print(f"\n🔍 EXTREME OUTLIERS:")

# Very north (Sumatra/Borneo)
very_north = df_orig[df_orig['latitude'] > 0]
print(f"  Latitude > 0 (North of equator): {len(very_north)} records")
if len(very_north) > 0:
    print(f"    Range: {very_north['latitude'].min():.4f} to {very_north['latitude'].max():.4f}")

# Very west (Sumatra)
very_west = df_orig[df_orig['longitude'] < 100]
print(f"  Longitude < 100 (Sumatra region): {len(very_west)} records")
if len(very_west) > 0:
    print(f"    Range: {very_west['longitude'].min():.4f} to {very_west['longitude'].max():.4f}")

# Very east (Sulawesi/Papua)
very_east = df_orig[df_orig['longitude'] > 115]
print(f"  Longitude > 115 (Sulawesi/Papua region): {len(very_east)} records")
if len(very_east) > 0:
    print(f"    Range: {very_east['longitude'].min():.4f} to {very_east['longitude'].max():.4f}")

# ROOT CAUSE HYPOTHESIS
print(f"\n" + "=" * 80)
print("🎯 ROOT CAUSE HYPOTHESIS")
print("=" * 80)

print("""
The scattered coordinates are from the ORIGINAL PDF extraction, not from interpolation!

ISSUES IDENTIFIED:
1. Many records have exactly -7.0, 108.0 (rounded/placeholder values)
2. Some coordinates are completely wrong (lon=123, lon=95, lat=7.0)
3. These bad coordinates were marked as 'valid' because they're within Indonesia bounds
4. The interpolation script PRESERVED these bad values instead of fixing them

SOLUTION NEEDED:
- Remove ALL coordinates outside West Java bounds (-8.5 to -5.5, 105.0 to 109.0)
- Mark rounded values (-7.0, 108.0) as invalid
- Re-interpolate ALL invalid coordinates from valid neighbors
- Only use properly validated West Java coordinates as centroids
""")

# Save analysis
suspicious.to_csv('D:/CPCL/analysis_bad_coordinates.csv', index=False)
print(f"\n✅ Saved bad coordinates analysis to: analysis_bad_coordinates.csv")
