"""
Clean the CSV data - remove records with invalid coordinates that slipped through
"""
import pandas as pd

# Load data
df = pd.read_csv(r'D:\CPCL\processed_data\cpcl_webapp_data.csv')

print("=" * 80)
print("CLEANING CORRUPTED COORDINATE VALUES")
print("=" * 80)

original_count = len(df)
print(f"\nOriginal records: {original_count}")

# Convert to numeric
df['latitude'] = pd.to_numeric(df['latitude'], errors='coerce')
df['longitude'] = pd.to_numeric(df['longitude'], errors='coerce')

# Find invalid coordinates
invalid_lat = df[(df['latitude'].notna()) & ((df['latitude'] < -11) | (df['latitude'] > 11))]
invalid_lon = df[(df['longitude'].notna()) & ((df['longitude'] < 95) | (df['longitude'] > 141))]

print(f"\nInvalid latitude values (outside -11 to 11):")
print(f"  Count: {len(invalid_lat)}")
if len(invalid_lat) > 0:
    print(f"  Examples:")
    for idx, row in invalid_lat.head(5).iterrows():
        print(f"    #{row['no']}: lat={row['latitude']}, lon={row['longitude']}, {row['kelompok_tani']}")

print(f"\nInvalid longitude values (outside 95 to 141):")
print(f"  Count: {len(invalid_lon)}")
if len(invalid_lon) > 0:
    print(f"  Examples:")
    for idx, row in invalid_lon.head(5).iterrows():
        print(f"    #{row['no']}: lat={row['latitude']}, lon={row['longitude']}, {row['kelompok_tani']}")

# Fix: Set invalid coordinates to NULL and update coord_quality
df.loc[(df['latitude'].notna()) & ((df['latitude'] < -11) | (df['latitude'] > 11)), 'latitude'] = None
df.loc[(df['longitude'].notna()) & ((df['longitude'] < 95) | (df['longitude'] > 141)), 'longitude'] = None

# Recalculate coord_quality
def update_coord_quality(row):
    has_lat = pd.notna(row['latitude'])
    has_lon = pd.notna(row['longitude'])
    
    if has_lat and has_lon:
        return 'complete'
    elif has_lat or has_lon:
        return 'partial'
    else:
        return None

df['coord_quality'] = df.apply(update_coord_quality, axis=1)

# Count updated stats
complete_coords = len(df[df['coord_quality'] == 'complete'])
partial_coords = len(df[df['coord_quality'] == 'partial'])
no_coords = len(df[df['coord_quality'].isna()])

print(f"\n" + "=" * 80)
print("UPDATED STATISTICS:")
print("=" * 80)
print(f"Total records: {len(df)}")
print(f"Complete coordinates: {complete_coords} ({complete_coords/len(df)*100:.1f}%)")
print(f"Partial coordinates: {partial_coords} ({partial_coords/len(df)*100:.1f}%)")
print(f"No coordinates: {no_coords} ({no_coords/len(df)*100:.1f}%)")

# Check ranges now
lat_valid = df['latitude'].dropna()
lon_valid = df['longitude'].dropna()

print(f"\nCoordinate ranges after cleaning:")
print(f"  Latitude: {lat_valid.min():.6f} to {lat_valid.max():.6f}")
print(f"  Longitude: {lon_valid.min():.6f} to {lon_valid.max():.6f}")

# Save cleaned data
output_path = r'D:\CPCL\processed_data\cpcl_webapp_data_cleaned.csv'
df.to_csv(output_path, index=False)

print(f"\n✓ Cleaned data saved to: {output_path}")
print(f"✓ Safe to import with DECIMAL(10, 7) precision")
print("=" * 80)
