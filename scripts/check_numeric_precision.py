"""
Check numeric field ranges in CSV to determine proper DECIMAL precision
"""
import pandas as pd
import numpy as np

# Load data
df = pd.read_csv(r'D:\CPCL\processed_data\cpcl_webapp_data.csv')

print("=" * 80)
print("NUMERIC FIELD ANALYSIS FOR SQL SCHEMA")
print("=" * 80)

numeric_fields = {
    'latitude': df['latitude'],
    'longitude': df['longitude'],
    'luas_lahan_ha': df['luas_lahan_ha'],
    'alokasi_poc_liter': df['alokasi_poc_liter'],
    'customer_value': df['customer_value']
}

for field_name, series in numeric_fields.items():
    # Convert to numeric, coerce errors
    series_numeric = pd.to_numeric(series, errors='coerce')
    
    # Get stats
    valid_count = series_numeric.notna().sum()
    min_val = series_numeric.min()
    max_val = series_numeric.max()
    
    if pd.notna(min_val) and pd.notna(max_val):
        # Calculate required precision
        max_abs = max(abs(min_val), abs(max_val))
        
        # Count digits before and after decimal
        max_str = f"{max_abs:.10f}"
        if '.' in max_str:
            before_decimal = len(max_str.split('.')[0])
            after_decimal = len(max_str.split('.')[1].rstrip('0'))
        else:
            before_decimal = len(max_str)
            after_decimal = 0
        
        total_digits = before_decimal + after_decimal
        
        print(f"\n{field_name.upper()}:")
        print(f"  Valid records: {valid_count}")
        print(f"  Min value: {min_val}")
        print(f"  Max value: {max_val}")
        print(f"  Max absolute: {max_abs}")
        print(f"  Digits before decimal: {before_decimal}")
        print(f"  Digits after decimal: {after_decimal}")
        print(f"  Current schema: DECIMAL(10, 7) - MAX: ±999.9999999")
        
        if field_name in ['latitude', 'longitude']:
            recommended = f"DECIMAL({max(12, total_digits + 2)}, {max(8, after_decimal)})"
        else:
            recommended = f"DECIMAL({max(12, total_digits + 2)}, {min(4, after_decimal)})"
        
        print(f"  ✓ Recommended: {recommended}")
        
        # Check if current schema can hold the value
        if field_name in ['latitude', 'longitude']:
            if max_abs >= 1000:
                print(f"  ⚠️  ERROR: Value {max_abs} exceeds DECIMAL(10,7) limit of 999!")
        else:
            if max_abs >= 100000000:  # DECIMAL(10,2) can hold up to 99999999.99
                print(f"  ⚠️  ERROR: Value {max_abs} exceeds DECIMAL(10,2) limit!")

print("\n" + "=" * 80)
print("RECOMMENDED SCHEMA CHANGES:")
print("=" * 80)
print("""
latitude DECIMAL(12, 8),     -- Was: DECIMAL(10, 7) - allows wider range
longitude DECIMAL(12, 8),    -- Was: DECIMAL(10, 7) - allows wider range
luas_lahan_ha DECIMAL(12, 4),    -- Was: DECIMAL(10, 2) - more precision
alokasi_poc_liter DECIMAL(12, 4), -- Was: DECIMAL(10, 2) - more precision
customer_value DECIMAL(15, 2),    -- Was: DECIMAL(10, 2) - larger values
""")
print("=" * 80)
