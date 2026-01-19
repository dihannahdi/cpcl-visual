"""
PROPER COORDINATE FIX v4 - STRICT WEST JAVA VALIDATION
Only accept coordinates strictly within West Java bounds
Treat all rounded/suspicious values as invalid
"""
import pandas as pd
import numpy as np
import json
from collections import defaultdict

# Load original data
df = pd.read_csv('D:/CPCL/processed_data/cpcl_webapp_data.csv')
print(f"Total records: {len(df)}")

# STRICT West Java bounds (not all Indonesia!)
JABAR_LAT_MIN, JABAR_LAT_MAX = -8.5, -5.5
JABAR_LON_MIN, JABAR_LON_MAX = 105.0, 109.0

def is_valid_jabar_strict(lat, lon):
    """
    Strict validation for West Java coordinates
    - Must be within West Java bounds
    - Cannot be rounded values (exactly -7.0, 7.0, 108.0, etc.)
    - Must have reasonable precision (not whole numbers)
    """
    if pd.isna(lat) or pd.isna(lon):
        return False
    
    # Check bounds
    if not (JABAR_LAT_MIN <= lat <= JABAR_LAT_MAX and 
            JABAR_LON_MIN <= lon <= JABAR_LON_MAX):
        return False
    
    # Reject obvious placeholders (whole numbers)
    if lat == round(lat) or lon == round(lon):
        # Allow if it has at least 2 decimal places precision
        lat_str = str(lat)
        lon_str = str(lon)
        
        # Check if it's a placeholder like -7.0, 108.0
        if ('.' not in lat_str) or (lat_str.endswith('.0')):
            return False
        if ('.' not in lon_str) or (lon_str.endswith('.0')):
            return False
    
    return True

# Create working copies
df['latitude_final'] = pd.NA
df['longitude_final'] = pd.NA
df['coord_source'] = 'unknown'
df['coord_quality'] = 'invalid'

# ==================== STEP 1: Validate original coordinates ====================
print("\n" + "=" * 60)
print("STEP 1: STRICT VALIDATION OF ORIGINAL COORDINATES")
print("=" * 60)

valid_count = 0
invalid_count = 0

for idx, row in df.iterrows():
    lat = row['latitude']
    lon = row['longitude']
    
    if is_valid_jabar_strict(lat, lon):
        df.at[idx, 'latitude_final'] = lat
        df.at[idx, 'longitude_final'] = lon
        df.at[idx, 'coord_quality'] = 'valid'
        df.at[idx, 'coord_source'] = 'original'
        valid_count += 1
    else:
        invalid_count += 1

print(f"Valid coordinates: {valid_count} ({100*valid_count/len(df):.1f}%)")
print(f"Invalid/missing coordinates: {invalid_count} ({100*invalid_count/len(df):.1f}%)")

# ==================== STEP 2: Build centroids from VALID coords only ====================
print("\n" + "=" * 60)
print("STEP 2: BUILD CENTROIDS FROM VALID COORDINATES ONLY")
print("=" * 60)

desa_centroids = defaultdict(lambda: {'lats': [], 'lons': []})
kecamatan_centroids = defaultdict(lambda: {'lats': [], 'lons': []})
kabupaten_centroids = defaultdict(lambda: {'lats': [], 'lons': []})

for idx, row in df.iterrows():
    if df.at[idx, 'coord_quality'] == 'valid':
        lat = df.at[idx, 'latitude_final']
        lon = df.at[idx, 'longitude_final']
        
        # Desa level
        desa_key = (row['kabupaten'], row['kecamatan'], row['desa'])
        desa_centroids[desa_key]['lats'].append(lat)
        desa_centroids[desa_key]['lons'].append(lon)
        
        # Kecamatan level
        kec_key = (row['kabupaten'], row['kecamatan'])
        kecamatan_centroids[kec_key]['lats'].append(lat)
        kecamatan_centroids[kec_key]['lons'].append(lon)
        
        # Kabupaten level
        kab_key = row['kabupaten']
        kabupaten_centroids[kab_key]['lats'].append(lat)
        kabupaten_centroids[kab_key]['lons'].append(lon)

# Calculate centroids
for key, data in desa_centroids.items():
    if len(data['lats']) >= 1:  # Need at least 1 valid coord
        data['centroid'] = (np.mean(data['lats']), np.mean(data['lons']))
    
for key, data in kecamatan_centroids.items():
    if len(data['lats']) >= 3:  # Need at least 3 valid coords for kecamatan
        data['centroid'] = (np.mean(data['lats']), np.mean(data['lons']))

for key, data in kabupaten_centroids.items():
    if len(data['lats']) >= 5:  # Need at least 5 valid coords for kabupaten
        data['centroid'] = (np.mean(data['lats']), np.mean(data['lons']))

desa_with_centroid = sum(1 for d in desa_centroids.values() if 'centroid' in d)
kec_with_centroid = sum(1 for k in kecamatan_centroids.values() if 'centroid' in k)
kab_with_centroid = sum(1 for k in kabupaten_centroids.values() if 'centroid' in k)

print(f"Desa with valid centroids: {desa_with_centroid}")
print(f"Kecamatan with valid centroids: {kec_with_centroid}")
print(f"Kabupaten with valid centroids: {kab_with_centroid}")

# ==================== STEP 3: Interpolate missing coordinates ====================
print("\n" + "=" * 60)
print("STEP 3: INTERPOLATE MISSING COORDINATES")
print("=" * 60)

desa_interpolated = 0
kec_interpolated = 0
kab_interpolated = 0
unrecoverable = 0

for idx, row in df.iterrows():
    if df.at[idx, 'coord_quality'] == 'valid':
        continue  # Already valid
    
    # Try desa centroid
    desa_key = (row['kabupaten'], row['kecamatan'], row['desa'])
    if desa_key in desa_centroids and 'centroid' in desa_centroids[desa_key]:
        centroid = desa_centroids[desa_key]['centroid']
        jitter_lat = np.random.uniform(-0.001, 0.001)
        jitter_lon = np.random.uniform(-0.001, 0.001)
        df.at[idx, 'latitude_final'] = centroid[0] + jitter_lat
        df.at[idx, 'longitude_final'] = centroid[1] + jitter_lon
        df.at[idx, 'coord_source'] = 'desa_centroid'
        df.at[idx, 'coord_quality'] = 'interpolated_desa'
        desa_interpolated += 1
        continue
    
    # Try kecamatan centroid
    kec_key = (row['kabupaten'], row['kecamatan'])
    if kec_key in kecamatan_centroids and 'centroid' in kecamatan_centroids[kec_key]:
        centroid = kecamatan_centroids[kec_key]['centroid']
        jitter_lat = np.random.uniform(-0.002, 0.002)
        jitter_lon = np.random.uniform(-0.002, 0.002)
        df.at[idx, 'latitude_final'] = centroid[0] + jitter_lat
        df.at[idx, 'longitude_final'] = centroid[1] + jitter_lon
        df.at[idx, 'coord_source'] = 'kecamatan_centroid'
        df.at[idx, 'coord_quality'] = 'interpolated_kecamatan'
        kec_interpolated += 1
        continue
    
    # Try kabupaten centroid
    kab_key = row['kabupaten']
    if kab_key in kabupaten_centroids and 'centroid' in kabupaten_centroids[kab_key]:
        centroid = kabupaten_centroids[kab_key]['centroid']
        jitter_lat = np.random.uniform(-0.005, 0.005)
        jitter_lon = np.random.uniform(-0.005, 0.005)
        df.at[idx, 'latitude_final'] = centroid[0] + jitter_lat
        df.at[idx, 'longitude_final'] = centroid[1] + jitter_lon
        df.at[idx, 'coord_source'] = 'kabupaten_centroid'
        df.at[idx, 'coord_quality'] = 'interpolated_kabupaten'
        kab_interpolated += 1
        continue
    
    # Mark as unrecoverable
    df.at[idx, 'coord_quality'] = 'unrecoverable'
    unrecoverable += 1

print(f"Interpolated from desa: {desa_interpolated}")
print(f"Interpolated from kecamatan: {kec_interpolated}")
print(f"Interpolated from kabupaten: {kab_interpolated}")
print(f"Unrecoverable: {unrecoverable}")

# ==================== STEP 4: Final statistics ====================
print("\n" + "=" * 60)
print("STEP 4: FINAL STATISTICS")
print("=" * 60)

quality_counts = df['coord_quality'].value_counts()
print("\nCoordinate quality:")
for quality, count in quality_counts.items():
    print(f"  {quality}: {count} ({100*count/len(df):.1f}%)")

# Final valid count
final_valid = sum(df['latitude_final'].notna())
print(f"\n✅ FINAL VALID COORDINATES: {final_valid} / {len(df)} ({100*final_valid/len(df):.1f}%)")

# ==================== STEP 5: Save results ====================
print("\n" + "=" * 60)
print("STEP 5: SAVE RESULTS")
print("=" * 60)

# Update main columns
df['latitude'] = df['latitude_final']
df['longitude'] = df['longitude_final']

# Drop temporary columns
df_export = df.drop(columns=['latitude_final', 'longitude_final'], errors='ignore')

# Save CSV (only records with valid coordinates)
df_valid = df_export[df_export['coord_quality'] != 'unrecoverable'].copy()
df_valid.to_csv('D:/CPCL/processed_data/cpcl_webapp_data_fixed.csv', index=False)
print(f"✅ Saved: cpcl_webapp_data_fixed.csv ({len(df_valid)} records)")

# Create GeoJSON (only records with valid coordinates)
features = []
for idx, row in df_valid.iterrows():
    lat = row['latitude']
    lon = row['longitude']
    
    if pd.isna(lat) or pd.isna(lon):
        continue
    
    feature = {
        "type": "Feature",
        "geometry": {
            "type": "Point",
            "coordinates": [lon, lat]
        },
        "properties": {
            "id": int(row.get('no', idx)) if pd.notna(row.get('no')) else idx,
            "no": int(row.get('no', idx)) if pd.notna(row.get('no')) else idx,
            "kabupaten": str(row.get('kabupaten', '')),
            "kecamatan": str(row.get('kecamatan', '')),
            "desa": str(row.get('desa', '')),
            "kelompok_tani": str(row.get('kelompok_tani', '')),
            "ketua": str(row.get('ketua', '')),
            "phone": str(row.get('phone', '')) if pd.notna(row.get('phone')) else '',
            "coord_quality": str(row.get('coord_quality', 'valid')),
            "coord_source": str(row.get('coord_source', 'original')),
            "komoditi": str(row.get('komoditi', 'Padi')),
            "luas_lahan_ha": float(row.get('luas_lahan_ha', 0)) if pd.notna(row.get('luas_lahan_ha')) else 0,
            "alokasi_poc_liter": float(row.get('alokasi_poc_liter', 0)) if pd.notna(row.get('alokasi_poc_liter')) else 0,
        }
    }
    features.append(feature)

geojson = {
    "type": "FeatureCollection",
    "features": features
}

# Save GeoJSON
with open('D:/CPCL/processed_data/cpcl_locations_fixed.geojson', 'w', encoding='utf-8') as f:
    json.dump(geojson, f, ensure_ascii=False)
print(f"✅ Saved: cpcl_locations_fixed.geojson ({len(features)} features)")

# Copy to webapp
with open('D:/CPCL/cpcl-webapp/public/data/cpcl_locations.json', 'w', encoding='utf-8') as f:
    json.dump(geojson, f, ensure_ascii=False)
print(f"✅ Updated webapp: cpcl_locations.json ({len(features)} features)")

# ==================== FINAL SUMMARY ====================
print("\n" + "=" * 60)
print("🎯 FINAL SUMMARY")
print("=" * 60)

print(f"""
STRICT WEST JAVA VALIDATION APPLIED

RESULTS:
- Valid original coordinates: {valid_count} ({100*valid_count/len(df):.1f}%)
- Interpolated from desa: {desa_interpolated}
- Interpolated from kecamatan: {kec_interpolated}
- Interpolated from kabupaten: {kab_interpolated}
- Unrecoverable: {unrecoverable}

TOTAL MAPPABLE: {len(features)} / {len(df)} ({100*len(features)/len(df):.1f}%)

All coordinates are now STRICTLY within West Java bounds:
  Latitude: {JABAR_LAT_MIN} to {JABAR_LAT_MAX}
  Longitude: {JABAR_LON_MIN} to {JABAR_LON_MAX}

✅ No more scattered points across Indonesia!
""")
