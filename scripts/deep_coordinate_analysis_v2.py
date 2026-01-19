"""
Deep Coordinate Analysis v2 - Comprehensive investigation of ALL 2,124 records
Goal: Identify root causes and recover as many coordinates as possible to reach 100%
"""
import pandas as pd
import numpy as np
import re
import json
from collections import defaultdict

# Load the original extracted data
df = pd.read_csv('D:/CPCL/processed_data/cpcl_webapp_data.csv')

print("=" * 80)
print("DEEP COORDINATE ANALYSIS v2 - COMPREHENSIVE INVESTIGATION")
print("=" * 80)
print(f"\nTotal records: {len(df)}")

# Indonesia bounds
INDONESIA_LAT_MIN, INDONESIA_LAT_MAX = -11, 11
INDONESIA_LON_MIN, INDONESIA_LON_MAX = 95, 141

# West Java specific bounds (more restrictive)
JABAR_LAT_MIN, JABAR_LAT_MAX = -8.5, -5.5
JABAR_LON_MIN, JABAR_LON_MAX = 105.0, 109.0

def is_valid_indonesia(lat, lon):
    """Check if coordinates are within Indonesia bounds"""
    if pd.isna(lat) or pd.isna(lon):
        return False
    return (INDONESIA_LAT_MIN <= lat <= INDONESIA_LAT_MAX and 
            INDONESIA_LON_MIN <= lon <= INDONESIA_LON_MAX)

def is_valid_jabar(lat, lon):
    """Check if coordinates are within West Java bounds"""
    if pd.isna(lat) or pd.isna(lon):
        return False
    return (JABAR_LAT_MIN <= lat <= JABAR_LAT_MAX and 
            JABAR_LON_MIN <= lon <= JABAR_LON_MAX)

def analyze_coordinate_value(val):
    """Analyze a single coordinate value for patterns"""
    if pd.isna(val):
        return 'null'
    if val == 0:
        return 'zero'
    if abs(val) > 1000:
        return 'corrupted_large'
    if -11 <= val <= 11:
        return 'possible_lat'
    if 95 <= val <= 141:
        return 'possible_lon'
    if -180 <= val <= 180:
        return 'plausible_range'
    return 'out_of_range'

# ==================== ANALYSIS 1: Current Status ====================
print("\n" + "=" * 60)
print("ANALYSIS 1: CURRENT COORDINATE STATUS")
print("=" * 60)

# Check all coordinate columns
lat_cols = [c for c in df.columns if 'lat' in c.lower()]
lon_cols = [c for c in df.columns if 'lon' in c.lower()]
print(f"\nLatitude columns found: {lat_cols}")
print(f"Longitude columns found: {lon_cols}")

# Use the main coordinate columns
lat_col = 'latitude' if 'latitude' in df.columns else lat_cols[0] if lat_cols else None
lon_col = 'longitude' if 'longitude' in df.columns else lon_cols[0] if lon_cols else None

if lat_col and lon_col:
    valid_count = sum(df.apply(lambda r: is_valid_indonesia(r[lat_col], r[lon_col]), axis=1))
    print(f"\nRecords with valid Indonesia coordinates: {valid_count} ({100*valid_count/len(df):.1f}%)")
    
    jabar_count = sum(df.apply(lambda r: is_valid_jabar(r[lat_col], r[lon_col]), axis=1))
    print(f"Records with valid West Java coordinates: {jabar_count} ({100*jabar_count/len(df):.1f}%)")

# ==================== ANALYSIS 2: Null Patterns ====================
print("\n" + "=" * 60)
print("ANALYSIS 2: NULL/MISSING COORDINATE PATTERNS")
print("=" * 60)

null_patterns = {
    'both_null': 0,
    'lat_only_null': 0,
    'lon_only_null': 0,
    'neither_null': 0
}

for _, row in df.iterrows():
    lat_null = pd.isna(row.get(lat_col))
    lon_null = pd.isna(row.get(lon_col))
    
    if lat_null and lon_null:
        null_patterns['both_null'] += 1
    elif lat_null and not lon_null:
        null_patterns['lat_only_null'] += 1
    elif lon_null and not lat_null:
        null_patterns['lon_only_null'] += 1
    else:
        null_patterns['neither_null'] += 1

print(f"\nBoth lat & lon NULL: {null_patterns['both_null']}")
print(f"Only latitude NULL: {null_patterns['lat_only_null']}")
print(f"Only longitude NULL: {null_patterns['lon_only_null']}")
print(f"Neither NULL (have values): {null_patterns['neither_null']}")

# ==================== ANALYSIS 3: Value Distribution ====================
print("\n" + "=" * 60)
print("ANALYSIS 3: COORDINATE VALUE DISTRIBUTION")
print("=" * 60)

lat_analysis = defaultdict(int)
lon_analysis = defaultdict(int)

for _, row in df.iterrows():
    lat_analysis[analyze_coordinate_value(row.get(lat_col))] += 1
    lon_analysis[analyze_coordinate_value(row.get(lon_col))] += 1

print("\nLatitude value analysis:")
for k, v in sorted(lat_analysis.items(), key=lambda x: -x[1]):
    print(f"  {k}: {v}")

print("\nLongitude value analysis:")
for k, v in sorted(lon_analysis.items(), key=lambda x: -x[1]):
    print(f"  {k}: {v}")

# ==================== ANALYSIS 4: Corrupted Values ====================
print("\n" + "=" * 60)
print("ANALYSIS 4: CORRUPTED COORDINATE VALUES")
print("=" * 60)

corrupted_records = []
for idx, row in df.iterrows():
    lat = row.get(lat_col)
    lon = row.get(lon_col)
    
    issues = []
    
    if pd.notna(lat):
        if abs(lat) > 1000:
            issues.append(f'lat_corrupted: {lat}')
        elif not (-11 <= lat <= 11):
            if not (95 <= lat <= 141):  # Not a swapped lon
                issues.append(f'lat_out_of_range: {lat}')
    
    if pd.notna(lon):
        if abs(lon) > 1000:
            issues.append(f'lon_corrupted: {lon}')
        elif not (95 <= lon <= 141):
            if not (-11 <= lon <= 11):  # Not a swapped lat
                issues.append(f'lon_out_of_range: {lon}')
    
    if issues:
        corrupted_records.append({
            'index': idx,
            'kelompok_tani': row.get('kelompok_tani', 'N/A'),
            'kabupaten': row.get('kabupaten', 'N/A'),
            'kecamatan': row.get('kecamatan', 'N/A'),
            'desa': row.get('desa', 'N/A'),
            'lat': lat,
            'lon': lon,
            'issues': '; '.join(issues)
        })

print(f"\nTotal records with corrupted/out-of-range values: {len(corrupted_records)}")
if corrupted_records[:10]:
    print("\nSample corrupted records:")
    for r in corrupted_records[:10]:
        print(f"  {r['kelompok_tani'][:30]:30} | lat={r['lat']} | lon={r['lon']} | {r['issues']}")

# ==================== ANALYSIS 5: Swapped Coordinates ====================
print("\n" + "=" * 60)
print("ANALYSIS 5: POTENTIALLY SWAPPED COORDINATES")
print("=" * 60)

swapped_candidates = []
for idx, row in df.iterrows():
    lat = row.get(lat_col)
    lon = row.get(lon_col)
    
    if pd.isna(lat) or pd.isna(lon):
        continue
    
    # Check if they're swapped (lat looks like lon and vice versa)
    lat_looks_like_lon = 95 <= lat <= 141
    lon_looks_like_lat = -11 <= lon <= 11
    
    if lat_looks_like_lon and lon_looks_like_lat:
        swapped_candidates.append({
            'index': idx,
            'kelompok_tani': row.get('kelompok_tani', 'N/A'),
            'original_lat': lat,
            'original_lon': lon,
            'corrected_lat': lon,
            'corrected_lon': lat
        })

print(f"\nPotentially swapped coordinates: {len(swapped_candidates)}")
if swapped_candidates[:5]:
    print("\nSample swapped candidates:")
    for s in swapped_candidates[:5]:
        print(f"  {s['kelompok_tani'][:30]:30} | orig: ({s['original_lat']}, {s['original_lon']}) -> corrected: ({s['corrected_lat']}, {s['corrected_lon']})")

# ==================== ANALYSIS 6: Recoverable by Location ====================
print("\n" + "=" * 60)
print("ANALYSIS 6: RECORDS MISSING COORDS BY LOCATION (GEOCODABLE)")
print("=" * 60)

# Group records by kabupaten/kecamatan/desa with and without coords
location_groups = defaultdict(lambda: {'with_coords': [], 'without_coords': []})

for idx, row in df.iterrows():
    lat = row.get(lat_col)
    lon = row.get(lon_col)
    
    key = (row.get('kabupaten', ''), row.get('kecamatan', ''), row.get('desa', ''))
    
    if is_valid_jabar(lat, lon):
        location_groups[key]['with_coords'].append({'lat': lat, 'lon': lon, 'idx': idx})
    else:
        location_groups[key]['without_coords'].append(idx)

# Find locations where we can interpolate from neighbors
recoverable_by_interpolation = 0
for key, data in location_groups.items():
    if data['with_coords'] and data['without_coords']:
        recoverable_by_interpolation += len(data['without_coords'])

print(f"\nLocations with mixed coord status: {sum(1 for k, v in location_groups.items() if v['with_coords'] and v['without_coords'])}")
print(f"Records recoverable by interpolation from same desa: {recoverable_by_interpolation}")

# Also check by kecamatan only
kec_groups = defaultdict(lambda: {'with_coords': [], 'without_coords': []})
for idx, row in df.iterrows():
    lat = row.get(lat_col)
    lon = row.get(lon_col)
    
    key = (row.get('kabupaten', ''), row.get('kecamatan', ''))
    
    if is_valid_jabar(lat, lon):
        kec_groups[key]['with_coords'].append({'lat': lat, 'lon': lon, 'idx': idx})
    else:
        kec_groups[key]['without_coords'].append(idx)

recoverable_by_kecamatan = 0
for key, data in kec_groups.items():
    if data['with_coords'] and data['without_coords']:
        recoverable_by_kecamatan += len(data['without_coords'])

print(f"Records recoverable by kecamatan centroid: {recoverable_by_kecamatan}")

# ==================== ANALYSIS 7: Summary of Recovery Potential ====================
print("\n" + "=" * 60)
print("ANALYSIS 7: RECOVERY POTENTIAL SUMMARY")
print("=" * 60)

# Current valid
current_valid = sum(df.apply(lambda r: is_valid_jabar(r[lat_col], r[lon_col]), axis=1))
missing = len(df) - current_valid

print(f"\nCurrent valid coordinates: {current_valid} ({100*current_valid/len(df):.1f}%)")
print(f"Missing/Invalid coordinates: {missing} ({100*missing/len(df):.1f}%)")

print("\nRecovery methods available:")
print(f"  1. Fix swapped coordinates: {len(swapped_candidates)}")
print(f"  2. Interpolate from same desa: {recoverable_by_interpolation}")
print(f"  3. Use kecamatan centroid: {recoverable_by_kecamatan}")

# ==================== ANALYSIS 8: Create Recovery Plan ====================
print("\n" + "=" * 60)
print("ANALYSIS 8: DETAILED RECORD CATEGORIZATION")
print("=" * 60)

categories = {
    'valid_jabar': [],
    'valid_indonesia_not_jabar': [],
    'swapped': [],
    'lat_only': [],
    'lon_only': [],
    'both_null': [],
    'corrupted_large': [],
    'out_of_range': [],
    'other': []
}

for idx, row in df.iterrows():
    lat = row.get(lat_col)
    lon = row.get(lon_col)
    
    if is_valid_jabar(lat, lon):
        categories['valid_jabar'].append(idx)
    elif is_valid_indonesia(lat, lon):
        categories['valid_indonesia_not_jabar'].append(idx)
    elif pd.isna(lat) and pd.isna(lon):
        categories['both_null'].append(idx)
    elif pd.isna(lat) and pd.notna(lon):
        categories['lat_only'].append(idx)
    elif pd.notna(lat) and pd.isna(lon):
        categories['lon_only'].append(idx)
    elif pd.notna(lat) and pd.notna(lon):
        # Check if swapped
        if 95 <= lat <= 141 and -11 <= lon <= 11:
            categories['swapped'].append(idx)
        elif abs(lat) > 1000 or abs(lon) > 1000:
            categories['corrupted_large'].append(idx)
        else:
            categories['out_of_range'].append(idx)
    else:
        categories['other'].append(idx)

print("\nDetailed categorization:")
total_recoverable = 0
for cat, indices in categories.items():
    print(f"  {cat}: {len(indices)}")
    if cat in ['swapped', 'valid_indonesia_not_jabar']:
        total_recoverable += len(indices)

# Save analysis results
analysis_results = {
    'total_records': len(df),
    'categories': {k: len(v) for k, v in categories.items()},
    'swapped_candidates': swapped_candidates,
    'corrupted_records': corrupted_records[:50],
    'location_groups_with_interpolation': [
        {
            'location': k,
            'has_coords': len(v['with_coords']),
            'missing_coords': len(v['without_coords'])
        }
        for k, v in location_groups.items()
        if v['with_coords'] and v['without_coords']
    ][:20]
}

with open('D:/CPCL/coordinate_analysis_results.json', 'w', encoding='utf-8') as f:
    json.dump(analysis_results, f, indent=2, default=str, ensure_ascii=False)

print("\n✅ Analysis saved to coordinate_analysis_results.json")

# ==================== FINAL RECOMMENDATIONS ====================
print("\n" + "=" * 60)
print("FINAL RECOMMENDATIONS")
print("=" * 60)

print(f"""
CURRENT STATUS:
- Valid West Java coordinates: {len(categories['valid_jabar'])} ({100*len(categories['valid_jabar'])/len(df):.1f}%)
- Total records: {len(df)}

IMMEDIATE FIXES (No geocoding needed):
1. Fix swapped coordinates: +{len(categories['swapped'])} records
2. Check valid_indonesia_not_jabar: {len(categories['valid_indonesia_not_jabar'])} records

REQUIRES INTERPOLATION:
3. Records with same desa as valid coords: {recoverable_by_interpolation} records
4. Records with same kecamatan as valid coords: {recoverable_by_kecamatan} records

LIKELY UNRECOVERABLE WITHOUT EXTERNAL DATA:
5. Both coordinates NULL: {len(categories['both_null'])} records
6. Corrupted large values: {len(categories['corrupted_large'])} records

ESTIMATED RECOVERY:
- Immediate fixes: +{len(categories['swapped']) + len(categories['valid_indonesia_not_jabar'])} records
- With interpolation: +{min(recoverable_by_interpolation, len(categories['both_null']) + len(categories['corrupted_large']))} records
- Potential total: {len(categories['valid_jabar']) + len(categories['swapped']) + len(categories['valid_indonesia_not_jabar']) + recoverable_by_interpolation} records
""")
