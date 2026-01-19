"""
Export detailed report of the 208 remaining partial records for manual review
"""
import pandas as pd

# Load processed data
df = pd.read_csv(r'D:\CPCL\processed_data\cpcl_webapp_data.csv', dtype=str)

# Load raw data for comparison
df_raw = pd.read_csv(r'D:\CPCL\extracted_data_v2\CPCL_all_data_combined.csv', dtype=str)

# Filter partial records
partial = df[df['coord_quality'] == 'partial'].copy()

print(f"Generating manual review report for {len(partial)} partial records...")

# Merge with raw data to show original values
partial_nos = partial['no'].astype(int).tolist()
raw_partial = df_raw[df_raw['No'].astype(int).isin(partial_nos)].copy()

# Create detailed report DataFrame
report_data = []

for idx, row in partial.iterrows():
    no = int(row['no'])
    
    # Get raw data
    raw_row = df_raw[df_raw['No'].astype(int) == no].iloc[0]
    
    # Determine issue type
    has_lat = pd.notna(row['latitude'])
    has_lon = pd.notna(row['longitude'])
    
    if has_lat and not has_lon:
        issue_type = "Missing Longitude"
    elif has_lon and not has_lat:
        issue_type = "Missing Latitude"
    else:
        issue_type = "Both Missing"
    
    report_data.append({
        'No': no,
        'Kelompok_Tani': row['kelompok_tani'],
        'Kabupaten': row['kabupaten'],
        'Kecamatan': row['kecamatan'],
        'Desa': row['desa'],
        'Issue_Type': issue_type,
        'Parsed_Latitude': row['latitude'],
        'Parsed_Longitude': row['longitude'],
        'Raw_Titik_Koordinat': str(raw_row.get('Titik Koordinat', 'N/A')),
        'Raw_Unnamed_Column': str(raw_row.get('Unnamed: 10', 'N/A')) if 'Unnamed: 10' in raw_row.index else 'N/A',
        'Phone': row['phone'] if pd.notna(row['phone']) else 'Missing',
    })

# Create DataFrame
report_df = pd.DataFrame(report_data)

# Sort by kabupaten and issue type
report_df = report_df.sort_values(['Kabupaten', 'Issue_Type', 'No'])

# Save to CSV
output_path = r'D:\CPCL\processed_data\partial_records_manual_review.csv'
report_df.to_csv(output_path, index=False, encoding='utf-8-sig')

print(f"✅ Report saved to: {output_path}")
print(f"\nSummary by Issue Type:")
print(report_df['Issue_Type'].value_counts())
print(f"\nSummary by Kabupaten:")
print(report_df['Kabupaten'].value_counts())
print(f"\nTotal records requiring manual review: {len(report_df)}")
print("\nRecommendation:")
print("1. Review Raw_Titik_Koordinat and Raw_Unnamed_Column values")
print("2. Manually correct coordinate values in source data")
print("3. Re-run processor after corrections")
print("4. Expected improvement: Up to 208 additional valid coordinates")
