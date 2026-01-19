import pandas as pd

# Load the data
df = pd.read_csv('D:/CPCL/processed_data/cpcl_webapp_data.csv')

print('=' * 80)
print('COMPREHENSIVE COORDINATE ANALYSIS')
print('=' * 80)

# Overall statistics
print(f'\n📊 OVERALL STATISTICS:')
print(f'   Total records: {len(df):,}')
print(f'   Records with phone: {df["phone"].notna().sum():,} ({df["phone"].notna().sum()/len(df)*100:.1f}%)')

# Coordinate analysis
print(f'\n📍 COORDINATE AVAILABILITY:')
print(f'   Records with latitude: {df["latitude"].notna().sum():,} ({df["latitude"].notna().sum()/len(df)*100:.1f}%)')
print(f'   Records with longitude: {df["longitude"].notna().sum():,} ({df["longitude"].notna().sum()/len(df)*100:.1f}%)')
print(f'   Records with BOTH lat AND lon: {(df["latitude"].notna() & df["longitude"].notna()).sum():,} ({(df["latitude"].notna() & df["longitude"].notna()).sum()/len(df)*100:.1f}%)')

# Coordinate quality breakdown
print(f'\n🎯 COORDINATE QUALITY BREAKDOWN:')
quality_counts = df['coord_quality'].value_counts()
for quality, count in quality_counts.items():
    print(f'   {quality}: {count:,} ({count/len(df)*100:.1f}%)')

# Missing data analysis
print(f'\n❌ MISSING DATA ANALYSIS:')
missing_coords = df[df['coord_quality'].isna() | (df['coord_quality'] == 'missing')]
print(f'   Records with missing coordinates: {len(missing_coords):,}')

partial_coords = df[df['coord_quality'] == 'partial']
print(f'   Records with partial coordinates: {len(partial_coords):,}')
print(f'   - Has latitude only: {(partial_coords["latitude"].notna() & partial_coords["longitude"].isna()).sum():,}')
print(f'   - Has longitude only: {(partial_coords["latitude"].isna() & partial_coords["longitude"].notna()).sum():,}')

valid_coords = df[df['coord_quality'] == 'valid']
print(f'   Records with valid coordinates: {len(valid_coords):,}')

# Breakdown by Kabupaten
print(f'\n🗺️ COORDINATE COMPLETENESS BY KABUPATEN:')
print('-' * 80)
coord_by_kab = df.groupby('kabupaten').agg({
    'kelompok_tani': 'count',
    'latitude': lambda x: x.notna().sum(),
    'longitude': lambda x: x.notna().sum(),
    'coord_quality': lambda x: (x == 'valid').sum()
}).rename(columns={
    'kelompok_tani': 'Total',
    'latitude': 'Has Lat',
    'longitude': 'Has Lon',
    'coord_quality': 'Valid (Both)'
})

coord_by_kab['Mappable %'] = (coord_by_kab['Valid (Both)'] / coord_by_kab['Total'] * 100).round(1)
coord_by_kab = coord_by_kab.sort_values('Total', ascending=False)
print(coord_by_kab.to_string())

# Sample of problematic records
print(f'\n📋 SAMPLE OF PARTIAL COORDINATE RECORDS (First 15):')
print('-' * 80)
sample = df[df['coord_quality'] == 'partial'][['kelompok_tani', 'kabupaten', 'latitude', 'longitude', 'coord_quality']].head(15)
print(sample.to_string(index=False))

# Facebook vs Map data
print(f'\n💡 KEY INSIGHTS:')
print(f'   • Facebook CSV has {df["phone"].notna().sum():,} records (needs phone only)')
print(f'   • Map display has {(df["latitude"].notna() & df["longitude"].notna()).sum():,} records (needs lat AND lon)')
print(f'   • Missing from map: {len(df) - (df["latitude"].notna() & df["longitude"].notna()).sum():,} records')
print(f'\n   REASON: Original PDF had incomplete coordinate data')
print(f'   - Most records have latitude OR longitude, not both')
print(f'   - Some coordinates were in corrupted format')
print(f'   - Some coordinates were missing entirely')

print(f'\n🔧 RECOMMENDATIONS:')
print(f'   1. Manual geocoding for {len(partial_coords):,} partial records')
print(f'   2. Use Desa/Kecamatan/Kabupaten for approximate geocoding')
print(f'   3. Use Google Maps Geocoding API for batch processing')
print(f'   4. Contact data source for complete GPS coordinates')

print('\n' + '=' * 80)
