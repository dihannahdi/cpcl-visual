"""
Regenerate GeoJSON with cleaned data
"""
import pandas as pd
import json

# Load cleaned data
df = pd.read_csv(r'D:\CPCL\processed_data\cpcl_webapp_data_cleaned.csv')

# Filter for complete coordinates
complete = df[df['coord_quality'] == 'complete'].copy()

print(f"Generating GeoJSON for {len(complete)} locations...")

# Create GeoJSON structure
geojson = {
    "type": "FeatureCollection",
    "features": []
}

for idx, row in complete.iterrows():
    feature = {
        "type": "Feature",
        "geometry": {
            "type": "Point",
            "coordinates": [float(row['longitude']), float(row['latitude'])]
        },
        "properties": {
            "no": int(row['no']),
            "kelompok_tani": str(row['kelompok_tani']),
            "kabupaten": str(row['kabupaten']),
            "kecamatan": str(row['kecamatan']),
            "desa": str(row['desa']),
            "ketua": str(row['ketua']) if pd.notna(row['ketua']) else None,
            "phone": str(row['phone']) if pd.notna(row['phone']) else None,
            "komoditi": str(row['komoditi']) if pd.notna(row['komoditi']) else 'Padi',
            "luas_lahan_ha": float(row['luas_lahan_ha']) if pd.notna(row['luas_lahan_ha']) else None,
            "alokasi_poc_liter": float(row['alokasi_poc_liter']) if pd.notna(row['alokasi_poc_liter']) else None
        }
    }
    geojson["features"].append(feature)

# Save GeoJSON
output_path = r'D:\CPCL\processed_data\cpcl_locations_cleaned.geojson'
with open(output_path, 'w', encoding='utf-8') as f:
    json.dump(geojson, f, ensure_ascii=False, indent=2)

print(f"✓ GeoJSON saved: {output_path}")
print(f"✓ Total features: {len(complete)}")
print(f"✓ File size: {len(json.dumps(geojson)) / 1024:.1f} KB")
