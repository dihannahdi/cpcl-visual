"""
Analyze the 178 partial coordinate records in detail
"""
import pandas as pd
import numpy as np

# Load data
df = pd.read_csv(r'D:\CPCL\processed_data\cpcl_webapp_data.csv', dtype=str)

# Filter partial records
partial = df[df['coord_quality'] == 'partial'].copy()

print("=" * 80)
print(f"ANALYZING {len(partial)} PARTIAL COORDINATE RECORDS")
print("=" * 80)

# Pattern analysis
has_lat_only = partial[partial['latitude'].notna() & partial['longitude'].isna()]
has_lon_only = partial[partial['latitude'].isna() & partial['longitude'].notna()]
both_null = partial[partial['latitude'].isna() & partial['longitude'].isna()]

print(f"\n📊 Pattern Breakdown:")
print(f"   Has latitude only:  {len(has_lat_only)} ({len(has_lat_only)/len(partial)*100:.1f}%)")
print(f"   Has longitude only: {len(has_lon_only)} ({len(has_lon_only)/len(partial)*100:.1f}%)")
print(f"   Both null:          {len(both_null)} ({len(both_null)/len(partial)*100:.1f}%)")

# Sample records with latitude only
if len(has_lat_only) > 0:
    print(f"\n🔍 Sample Records with LATITUDE ONLY (first 10):")
    print("=" * 80)
    sample = has_lat_only[['no', 'kelompok_tani', 'kabupaten', 'latitude', 'longitude']].head(10)
    for idx, row in sample.iterrows():
        print(f"  #{row['no']}: {row['kelompok_tani'][:30]:<30} | Lat: {row['latitude']:<12} | Lon: {row['longitude']}")

# Sample records with longitude only
if len(has_lon_only) > 0:
    print(f"\n🔍 Sample Records with LONGITUDE ONLY (first 10):")
    print("=" * 80)
    sample = has_lon_only[['no', 'kelompok_tani', 'kabupaten', 'latitude', 'longitude']].head(10)
    for idx, row in sample.iterrows():
        print(f"  #{row['no']}: {row['kelompok_tani'][:30]:<30} | Lat: {row['latitude']} | Lon: {row['longitude']:<12}")

# Check raw data to see what's in the original columns
print(f"\n🔍 Checking RAW data from extraction...")
df_raw = pd.read_csv(r'D:\CPCL\extracted_data_v2\CPCL_all_data_combined.csv', dtype=str)

# Get the same records from raw data
partial_nos = partial['no'].astype(int).tolist()
raw_partial = df_raw[df_raw['No'].astype(int).isin(partial_nos)].copy()

print(f"\n📋 RAW Data Analysis (first 10 partial records):")
print("=" * 80)
for idx, row in raw_partial.head(10).iterrows():
    titik = str(row.get('Titik Koordinat', 'N/A'))
    unnamed = str(row.get('Unnamed: 10', 'N/A')) if 'Unnamed: 10' in row.index else 'N/A'
    print(f"  #{row['No']}: {row['Kelompok Tani/Gapoktan'][:25]:<25}")
    print(f"       Titik Koordinat: '{titik}'")
    print(f"       Unnamed column:  '{unnamed}'")
    print()

# Distribution by Kabupaten
print(f"\n📍 Partial Records by Kabupaten:")
print("=" * 80)
kabupaten_dist = partial['kabupaten'].value_counts()
for kab, count in kabupaten_dist.items():
    print(f"   {kab}: {count}")

print("\n" + "=" * 80)
print("Analysis complete!")
print("=" * 80)
