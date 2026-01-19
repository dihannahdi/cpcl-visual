"""
Check VARCHAR field lengths to fix schema
"""
import pandas as pd

# Load cleaned data
df = pd.read_csv(r'D:\CPCL\processed_data\cpcl_webapp_data_cleaned.csv', dtype=str)

print("=" * 80)
print("VARCHAR FIELD LENGTH ANALYSIS")
print("=" * 80)

# Fields with VARCHAR constraints in schema
varchar_fields = {
    'kabupaten': ('VARCHAR(100)', 100),
    'kecamatan': ('VARCHAR(100)', 100),
    'desa': ('VARCHAR(100)', 100),
    'kelompok_tani': ('VARCHAR(200)', 200),
    'ketua': ('VARCHAR(200)', 200),
    'nik': ('VARCHAR(20)', 20),
    'simluhta': ('VARCHAR(10)', 10),
    'phone': ('VARCHAR(20)', 20),
    'komoditi': ('VARCHAR(50)', 50),
    'coord_quality': ('VARCHAR(20)', 20)
}

issues = []

for field_name, (current_type, max_len) in varchar_fields.items():
    if field_name in df.columns:
        series = df[field_name].fillna('')
        
        # Get max length
        max_actual = series.str.len().max()
        
        # Find examples of longest values
        longest = series[series.str.len() == max_actual].head(3).tolist()
        
        print(f"\n{field_name.upper()}:")
        print(f"  Current schema: {current_type}")
        print(f"  Max length found: {max_actual}")
        
        if max_actual > max_len:
            print(f"  ⚠️  ERROR: Exceeds limit by {max_actual - max_len} characters!")
            print(f"  Examples ({max_actual} chars):")
            for example in longest:
                print(f"    '{example[:80]}...' ({len(example)} chars)")
            recommended = max(max_len * 2, max_actual + 10)
            print(f"  ✓ Recommended: VARCHAR({recommended})")
            issues.append((field_name, current_type, f"VARCHAR({recommended})", max_actual))
        else:
            print(f"  ✓ OK (within limit)")

print("\n" + "=" * 80)
if issues:
    print("SCHEMA CHANGES REQUIRED:")
    print("=" * 80)
    for field, current, recommended, actual_len in issues:
        print(f"{field:20s} {current:15s} → {recommended:15s} (actual max: {actual_len})")
    
    print("\n" + "=" * 80)
    print("SQL UPDATE STATEMENTS:")
    print("=" * 80)
    for field, current, recommended, actual_len in issues:
        print(f"{field} {recommended},")
else:
    print("✓ ALL FIELDS WITHIN LIMITS")
    print("=" * 80)
