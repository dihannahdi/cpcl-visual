"""
CPCL Data Processor - Comprehensive Data Cleaning and Export
============================================================
This script:
1. Normalizes coordinate data (DMS, decimal, mixed formats)
2. Creates Facebook Custom Audience CSV with proper formatting
3. Generates clean data for web app deployment
"""

import pandas as pd
import numpy as np
import re
import json
import os
from datetime import datetime

# Configuration
INPUT_FILE = r"D:\CPCL\extracted_data_v2\CPCL_all_data_combined.csv"
OUTPUT_DIR = r"D:\CPCL\processed_data"

# Create output directory
os.makedirs(OUTPUT_DIR, exist_ok=True)

def log(message):
    """Print log with timestamp"""
    timestamp = datetime.now().strftime("%H:%M:%S")
    print(f"[{timestamp}] {message}")

def parse_coordinate(coord_str):
    """
    Parse various coordinate formats to decimal degrees using pandas best practices.
    Handles ALL edge cases found in CPCL data:
    - Decimal: -7.35153, 108.51847909
    - Comma as decimal: -7,35153, 108,378209
    - DMS: -7°6'49'', 108°23'55", -7'.17'25
    - Mixed formats: "-7,108159" (comma wrongly used)
    - Missing minus: "7,12503" → -7.12503 (Indonesian latitude context)
    - Extra spaces: "- 7, 39652", "- 7,23'33,"
    - Corrupted large numbers: "-65701074024120"
    - Multiple commas/quotes: "- 7,23'33,", "'108.44485'"
    - Malformed: "- 6.5720,107,41 10687"
    
    Following Context7 pandas best practices:
    - Use re.sub() for aggressive cleaning
    - Use re.match() for pattern matching from start
    - str.replace() chains for normalization
    - Handle None/NaN/empty strings safely
    """
    if pd.isna(coord_str) or coord_str == '' or coord_str is None:
        return None
    
    # Convert to string and normalize
    coord_str = str(coord_str).strip()
    
    # AGGRESSIVE PRE-CLEANING (pandas best practice: chain multiple operations)
    # Remove all types of quotes and normalize them
    coord_str = coord_str.replace("'", "'").replace('"', '"').replace('`', "'").replace(''', "'").replace(''', "'")
    
    # Remove any quote characters completely (they're causing issues)
    coord_str = re.sub(r'[\'\"′″`]', '', coord_str)
    
    # Normalize spaces around minus sign: "- 7" → "-7"
    coord_str = re.sub(r'-\s+', '-', coord_str)
    
    # Remove spaces around commas: "7, 39652" → "7,39652"
    coord_str = re.sub(r'\s*,\s*', ',', coord_str)
    
    # Extract ONLY the first coordinate value before any extra text
    # Examples: "108,30367,353,3m" → "108,30367"
    #           "108°19'26", 260,2m" → "108°19'26"
    #           "-7,456864982112520 ," → "-7,456864982112520"
    # Pattern: Take everything up to first space or multiple commas/periods
    first_coord = re.match(r'^(-?\d+[°,.]?\d*[′,.]?\d*[″,.]?\d*)', coord_str)
    if first_coord:
        coord_str = first_coord.group(1)
    
    # Remove trailing commas/periods: "7,12503," → "7,12503"
    coord_str = coord_str.rstrip(',').rstrip('.')
    
    # Strip any remaining whitespace and special chars
    coord_str = coord_str.strip("'\"`,. ")
    
    # Handle empty after cleanup
    if not coord_str or coord_str == '-' or coord_str == '.' or len(coord_str) < 1:
        return None
    
    try:
        # PATTERN 0: Detect obviously corrupt large numbers
        # Examples: "-65701074024120", "65348.0156107515"
        if len(coord_str.replace('-', '').replace('.', '').replace(',', '')) > 12:
            return None  # Too many digits, clearly corrupt
        
        # PATTERN 1: Simple decimal with dot or comma as separator (SIGNED numbers)
        # Examples: -7.35153, -7,35153, 108.51847909
        # Note: This pattern MUST require a minus sign for negative numbers
        # Positive numbers will be handled by Pattern 1.5 with minus sign logic
        simple_decimal_signed = re.match(r'^(-\d+)[,.](\d+)$', coord_str)
        if simple_decimal_signed:
            whole = simple_decimal_signed.group(1)
            decimal = simple_decimal_signed.group(2)
            result = float(f"{whole}.{decimal}")
            # Validate range for Indonesia
            # Fix: Indonesian longitude should NOT be negative (it's east of Prime Meridian)
            if -11 <= result <= 11:
                return result  # Valid latitude
            elif 95 <= abs(result) <= 141:
                return abs(result)  # Fix negative longitude typo
            return None  # Out of valid range
        
        # PATTERN 1.5: Positive number without sign in latitude position (missing minus)
        # Examples: "7,12503" → -7.12503, "108,4257" → 108.4257
        # Context: Indonesian latitudes (0-11) should be negative; longitudes (95-141) are positive
        # Also handles typos like "1084,0999" → "108,40999" → 108.40999
        positive_decimal = re.match(r'^(\d{1,4})[,.](\d+)$', coord_str)
        if positive_decimal:
            whole = positive_decimal.group(1)
            decimal = positive_decimal.group(2)
            value = float(f"{whole}.{decimal}")
            
            # If it's a small number (0-11), it's a latitude missing minus sign
            if 0 <= value <= 11:
                return -value  # Add missing minus sign for Indonesian latitude
            # Valid positive longitude range
            elif 95 <= value <= 141:
                return value
            # Handle typos like "1084,0999" → should be "108.40999"
            elif 1000 <= value <= 1500:
                # Extract first 3 digits as whole number
                fixed_value = value / 10  # 1084.0999 / 10 = 108.40999
                if 95 <= fixed_value <= 141:
                    return fixed_value
            return None  # Out of valid range
        
        # PATTERN 2: Pure integer without decimal (malformed - needs reconstruction)
        # Examples: -7127842 → -7.127842, 108517788 → 108.517788, -738319 → -7.38319
        #           1084174 → 108.4174 (typo with extra digit)
        pure_int = re.match(r'^(-?)(\d{5,})$', coord_str)
        if pure_int:
            sign = pure_int.group(1)
            digits = pure_int.group(2)
            
            # Determine decimal placement based on length and expected range
            # Indonesian longitude: 95-141 (3 digits before decimal)
            # Indonesian latitude: -11 to 6 (1-2 digits before decimal)
            
            if len(digits) >= 9:  # e.g., 108517788
                result = float(f"{sign}{digits[:3]}.{digits[3:]}")
            elif len(digits) == 8:  # e.g., 10851778
                result = float(f"{sign}{digits[:3]}.{digits[3:]}")
            elif len(digits) == 7:  # Could be lat -7127842 or lon 1084174 (typo)
                # Try both interpretations
                as_lat = float(f"{sign}{digits[0]}.{digits[1:]}")  # -7.127842
                as_lon_typo = float(f"{sign}{digits[:3]}.{digits[3:]}")  # 108.4174
                
                # Return the one that's in valid range
                if -11 <= as_lat <= 11:
                    return as_lat
                elif 95 <= as_lon_typo <= 141:
                    return as_lon_typo
                return None
            elif len(digits) == 6:  # e.g., -738319 → -7.38319
                # Could be latitude like -7.38319
                as_lat = float(f"{sign}{digits[0]}.{digits[1:]}")
                if -11 <= as_lat <= 11:
                    return as_lat
                # Or longitude like 108.319 (but less likely with only 6 digits)
                as_lon = float(f"{sign}{digits[:3]}.{digits[3:]}")
                if 95 <= as_lon <= 141:
                    return as_lon
                return None
            elif len(digits) == 5:  # e.g., 73831 → 7.3831 or -7.3831
                result = float(f"{sign}{digits[0]}.{digits[1:]}")
            else:
                result = float(f"{sign}{digits[:2]}.{digits[2:]}")
            
            # Validate range - FIX: Remove negative sign from longitude if present
            if 95 <= abs(result) <= 141:  # Indonesian longitude should be positive
                return abs(result)
            elif -11 <= result <= 11:  # Indonesian latitude should be negative
                return result
            return None
        
        # PATTERN 3: DMS format (Degrees Minutes Seconds)
        # Examples: -7°6'49'', 108°23'55", -7°.17'48"
        dms_pattern = r'^(-?\d+)°\.?(\d+)[\'′](\d+(?:\.\d+)?)?["\″\'\']*$'
        dms_match = re.match(dms_pattern, coord_str)
        if dms_match:
            degrees = float(dms_match.group(1))
            minutes = float(dms_match.group(2))
            seconds = float(dms_match.group(3)) if dms_match.group(3) else 0
            sign = -1 if degrees < 0 else 1
            decimal_degrees = sign * (abs(degrees) + minutes/60 + seconds/3600)
            return decimal_degrees
        
        # PATTERN 4: Alternative DMS with different quote styles
        # Examples: -7'.17'25, 108'23'23"
        dms_alt = r"^(-?\d+)['\"]\.?(\d+)['\"](\d+)?['\"]?$"
        dms_alt_match = re.match(dms_alt, coord_str)
        if dms_alt_match:
            degrees = float(dms_alt_match.group(1))
            minutes = float(dms_alt_match.group(2))
            seconds = float(dms_alt_match.group(3)) if dms_alt_match.group(3) else 0
            sign = -1 if degrees < 0 else 1
            decimal_degrees = sign * (abs(degrees) + minutes/60 + seconds/3600)
            return decimal_degrees
        
        # PATTERN 5: Decimal with trailing junk
        # Examples: "-7.35153,", "108.32839.", "-7.31705,"
        decimal_messy = re.match(r'^(-?\d+\.?\d*)[,.\s]*.*$', coord_str)
        if decimal_messy:
            value = decimal_messy.group(1)
            if value and value not in ['-', '.', '-.']:
                return float(value)
        
        # PATTERN 6: Comma wrongly used (ambiguous)
        # Examples: "-7,108159" could be -7.108159 OR two separate values
        # Context: If this is a single coordinate field, treat as decimal
        comma_wrong = re.match(r'^(-?\d+),(\d+)$', coord_str)
        if comma_wrong:
            first = comma_wrong.group(1)
            second = comma_wrong.group(2)
            # If second part is long (6+ digits), it's likely fractional part
            if len(second) >= 6:
                return float(f"{first}.{second}")
            # If second part is 3-5 digits, also likely fractional
            elif len(second) >= 3:
                return float(f"{first}.{second}")
        
        # PATTERN 7: Last resort - extract all digits and attempt conversion
        # Remove all non-digit characters except minus and dot
        cleaned = re.sub(r'[^\d.-]', '', coord_str)
        if cleaned and cleaned not in ['-', '.', '-.']:
            # Check for multiple dots (invalid)
            if cleaned.count('.') <= 1:
                return float(cleaned)
            
    except (ValueError, TypeError, AttributeError) as e:
        # Log parsing failures for debugging
        pass
    
    return None

def extract_lat_lon(row):
    """
    Extract latitude and longitude from row data.
    Handles multiple coordinate formats:
    1. Two separate columns: 'Titik Koordinat' (latitude) + unnamed column (longitude)
    2. Single column with comma-separated: "-7.35153,108.51847909"
    3. Both values in one column each: "-7,108159" and "108,378209"
    """
    lat = None
    lon = None
    
    # STRATEGY 1: Read from 'Titik Koordinat' column (primary latitude source)
    if 'Titik Koordinat' in row.index and pd.notna(row['Titik Koordinat']):
        coord_val = str(row['Titik Koordinat']).strip()
        
        # Check if it contains both coordinates (comma-separated)
        if ',' in coord_val or ';' in coord_val:
            parts = re.split(r'[,;\s]+', coord_val)
            for part in parts:
                parsed = parse_coordinate(part.strip())
                if parsed is not None:
                    # Indonesian coords: lat -11 to 6, lon 95 to 141
                    if 95 <= parsed <= 141 and lon is None:
                        lon = parsed
                    elif -11 <= parsed <= 6 and lat is None:
                        lat = parsed
        else:
            # Single value - likely latitude
            lat = parse_coordinate(coord_val)
    
    # STRATEGY 2: Read from unnamed column (common longitude source)
    # Look for columns with empty names or 'Unnamed:' prefix
    unnamed_cols = [col for col in row.index if col == '' or str(col).startswith('Unnamed') or pd.isna(col)]
    
    for col in unnamed_cols:
        if pd.notna(row[col]):
            val_str = str(row[col]).strip()
            if val_str:
                parsed = parse_coordinate(val_str)
                if parsed is not None:
                    # Determine type based on value range
                    if 95 <= parsed <= 141:
                        # Longitude range for Indonesia
                        if lon is None:
                            lon = parsed
                    elif -11 <= parsed <= 6:
                        # Latitude range for Indonesia
                        if lat is None:
                            lat = parsed
                    # If already have lat, assume this is lon (even if out of typical range)
                    elif lat is not None and lon is None:
                        lon = parsed
    
    # STRATEGY 3: Try finding coordinate columns by header name patterns
    coord_column_patterns = [
        'longitude', 'lon', 'lng', 'bujur', 'x', 'east',
        'latitude', 'lat', 'lintang', 'y', 'north'
    ]
    
    for col in row.index:
        col_lower = str(col).lower().strip()
        if any(pattern in col_lower for pattern in coord_column_patterns):
            if pd.notna(row[col]):
                parsed = parse_coordinate(str(row[col]))
                if parsed is not None:
                    if 'lon' in col_lower or 'bujur' in col_lower or 'east' in col_lower:
                        lon = parsed if lon is None else lon
                    elif 'lat' in col_lower or 'lintang' in col_lower or 'north' in col_lower:
                        lat = parsed if lat is None else lat
    
    return lat, lon

def normalize_phone_number(phone):
    """
    Normalize phone number to Indonesian format with country code.
    Input: 085353234008, 08124013923, etc.
    Output: +6285353234008
    """
    if pd.isna(phone) or phone == '':
        return None
    
    phone = str(phone).strip()
    
    # Remove all non-digit characters
    digits = re.sub(r'\D', '', phone)
    
    # Handle common Indonesian formats
    if digits.startswith('0'):
        # Replace leading 0 with 62
        digits = '62' + digits[1:]
    elif digits.startswith('62'):
        pass  # Already has country code
    elif digits.startswith('8'):
        # Missing leading 0, add 62
        digits = '62' + digits
    
    # Validate length (Indonesian mobile: 62 + 9-12 digits)
    if len(digits) >= 11 and len(digits) <= 15:
        return '+' + digits
    
    return None

def extract_first_name(full_name):
    """Extract first name from full name"""
    if pd.isna(full_name) or full_name == '':
        return ''
    
    name = str(full_name).strip()
    # Remove titles
    name = re.sub(r'^(H\.|Hj\.|Dr\.|Ir\.|Drs\.?|S\.Pd\.?|M\.Pd\.?)\s*', '', name, flags=re.IGNORECASE)
    
    # Get first name (first word)
    parts = name.split()
    if parts:
        return parts[0]
    return name

def extract_last_name(full_name):
    """Extract last name from full name"""
    if pd.isna(full_name) or full_name == '':
        return ''
    
    name = str(full_name).strip()
    # Remove titles
    name = re.sub(r'^(H\.|Hj\.|Dr\.|Ir\.|Drs\.?|S\.Pd\.?|M\.Pd\.?)\s*', '', name, flags=re.IGNORECASE)
    name = re.sub(r',?\s*(S\.Pd\.?|M\.Pd\.?)$', '', name, flags=re.IGNORECASE)
    
    # Get last name (last word if multiple words)
    parts = name.split()
    if len(parts) > 1:
        return parts[-1]
    return ''

def calculate_customer_value(luas_lahan, alokasi_poc):
    """Calculate customer value based on land area and POC allocation"""
    try:
        luas = float(luas_lahan) if pd.notna(luas_lahan) else 0
        poc = float(alokasi_poc) if pd.notna(alokasi_poc) else 0
        # Simple value calculation: weighted sum
        return round(luas * 10 + poc * 0.5, 2)
    except:
        return 0

def process_cpcl_data():
    """Main processing function"""
    log("=" * 60)
    log("CPCL Data Processor - Starting")
    log("=" * 60)
    
    # Load data
    log("Loading data...")
    df = pd.read_csv(INPUT_FILE, dtype=str)
    log(f"  Loaded {len(df)} records with {len(df.columns)} columns")
    log(f"  Columns: {list(df.columns)}")
    
    # =========================================
    # PHASE 1: Coordinate Normalization
    # =========================================
    log("\nPhase 1: Normalizing coordinates...")
    
    latitudes = []
    longitudes = []
    coord_quality = []
    
    for idx, row in df.iterrows():
        lat, lon = extract_lat_lon(row)
        latitudes.append(lat)
        longitudes.append(lon)
        
        # Quality assessment
        if lat is not None and lon is not None:
            # Validate Indonesian coordinates
            if -11 <= lat <= 6 and 95 <= lon <= 141:
                coord_quality.append('valid')
            else:
                coord_quality.append('out_of_bounds')
        elif lat is not None or lon is not None:
            coord_quality.append('partial')
        else:
            coord_quality.append('missing')
    
    df['latitude'] = latitudes
    df['longitude'] = longitudes
    df['coord_quality'] = coord_quality
    
    # Statistics
    valid_coords = sum(1 for q in coord_quality if q == 'valid')
    partial_coords = sum(1 for q in coord_quality if q == 'partial')
    missing_coords = sum(1 for q in coord_quality if q == 'missing')
    
    log(f"  Valid coordinates: {valid_coords} ({valid_coords/len(df)*100:.1f}%)")
    log(f"  Partial coordinates: {partial_coords} ({partial_coords/len(df)*100:.1f}%)")
    log(f"  Missing coordinates: {missing_coords} ({missing_coords/len(df)*100:.1f}%)")
    
    # =========================================
    # PHASE 2: Data Cleaning
    # =========================================
    log("\nPhase 2: Cleaning data...")
    
    # Normalize phone numbers
    df['phone_normalized'] = df['No Handphone'].apply(normalize_phone_number)
    valid_phones = df['phone_normalized'].notna().sum()
    log(f"  Valid phone numbers: {valid_phones} ({valid_phones/len(df)*100:.1f}%)")
    
    # Extract names
    df['first_name'] = df['Ketua'].apply(extract_first_name)
    df['last_name'] = df['Ketua'].apply(extract_last_name)
    
    # Calculate customer value
    df['customer_value'] = df.apply(
        lambda row: calculate_customer_value(row.get('Luas Lahan (Ha)'), row.get('Alokasi POC (liter)')),
        axis=1
    )
    
    # Clean NIK (remove leading apostrophe)
    df['NIK_clean'] = df['NIK'].apply(lambda x: str(x).strip("'") if pd.notna(x) else '')
    
    # =========================================
    # PHASE 3: Create Facebook Custom Audience CSV
    # =========================================
    log("\nPhase 3: Creating Facebook Custom Audience CSV...")
    
    fb_audience = pd.DataFrame()
    
    # Primary identifiers
    fb_audience['phone'] = df['phone_normalized']
    
    # Additional identifiers for better matching
    fb_audience['fn'] = df['first_name']  # First name
    fb_audience['ln'] = df['last_name']   # Last name
    fb_audience['ct'] = df['Desa']        # City (using village as most specific)
    fb_audience['st'] = df['Kabupaten/Kota'].str.replace('Kabupaten ', '').str.replace('Kota ', '')  # State/Province
    fb_audience['country'] = 'ID'         # Country code (Indonesia)
    
    # Customer value for lookalike audiences
    fb_audience['value'] = df['customer_value']
    
    # Filter to only records with valid phone numbers
    fb_audience_valid = fb_audience[fb_audience['phone'].notna()].copy()
    
    # Export Facebook Audience CSV
    fb_output = os.path.join(OUTPUT_DIR, "facebook_custom_audience.csv")
    fb_audience_valid.to_csv(fb_output, index=False, encoding='utf-8-sig')
    log(f"  Created: facebook_custom_audience.csv ({len(fb_audience_valid)} records)")
    
    # Also create a version with all data (even without phone) for reference
    fb_all_output = os.path.join(OUTPUT_DIR, "facebook_audience_all.csv")
    fb_audience.to_csv(fb_all_output, index=False, encoding='utf-8-sig')
    log(f"  Created: facebook_audience_all.csv ({len(fb_audience)} records)")
    
    # =========================================
    # PHASE 4: Create Clean Dataset for Web App
    # =========================================
    log("\nPhase 4: Creating clean dataset for web app...")
    
    webapp_data = pd.DataFrame()
    webapp_data['id'] = range(1, len(df) + 1)
    webapp_data['no'] = df['No']
    webapp_data['kabupaten'] = df['Kabupaten/Kota']
    webapp_data['kecamatan'] = df['Kecamatan']
    webapp_data['desa'] = df['Desa']
    webapp_data['kelompok_tani'] = df['Kelompok Tani/Gapoktan']
    webapp_data['ketua'] = df['Ketua']
    webapp_data['nik'] = df['NIK_clean']
    webapp_data['simluhta'] = df['Terdaftar di SIMLUHTA N']
    webapp_data['phone'] = df['phone_normalized']
    webapp_data['latitude'] = df['latitude']
    webapp_data['longitude'] = df['longitude']
    webapp_data['coord_quality'] = df['coord_quality']
    webapp_data['komoditi'] = df['Komoditi']
    webapp_data['luas_lahan_ha'] = pd.to_numeric(df['Luas Lahan (Ha)'], errors='coerce')
    webapp_data['alokasi_poc_liter'] = pd.to_numeric(df['Alokasi POC (liter)'], errors='coerce')
    webapp_data['customer_value'] = df['customer_value']
    
    # Export for web app
    webapp_output = os.path.join(OUTPUT_DIR, "cpcl_webapp_data.csv")
    webapp_data.to_csv(webapp_output, index=False, encoding='utf-8-sig')
    log(f"  Created: cpcl_webapp_data.csv ({len(webapp_data)} records)")
    
    # Export as JSON for easy frontend consumption
    webapp_json = os.path.join(OUTPUT_DIR, "cpcl_webapp_data.json")
    webapp_data.to_json(webapp_json, orient='records', indent=2, force_ascii=False)
    log(f"  Created: cpcl_webapp_data.json")
    
    # =========================================
    # PHASE 5: Create Summary Statistics
    # =========================================
    log("\nPhase 5: Creating summary statistics...")
    
    # Summary by Kabupaten
    summary_kab = webapp_data.groupby('kabupaten').agg({
        'id': 'count',
        'luas_lahan_ha': 'sum',
        'alokasi_poc_liter': 'sum',
        'latitude': lambda x: x.notna().sum(),
        'phone': lambda x: x.notna().sum()
    }).rename(columns={
        'id': 'total_kelompok',
        'luas_lahan_ha': 'total_luas_ha',
        'alokasi_poc_liter': 'total_poc_liter',
        'latitude': 'with_coordinates',
        'phone': 'with_phone'
    }).reset_index()
    
    summary_kab_output = os.path.join(OUTPUT_DIR, "summary_by_kabupaten.csv")
    summary_kab.to_csv(summary_kab_output, index=False, encoding='utf-8-sig')
    log(f"  Created: summary_by_kabupaten.csv")
    
    # Summary by Kecamatan
    summary_kec = webapp_data.groupby(['kabupaten', 'kecamatan']).agg({
        'id': 'count',
        'luas_lahan_ha': 'sum',
        'alokasi_poc_liter': 'sum',
        'latitude': lambda x: x.notna().sum()
    }).rename(columns={
        'id': 'total_kelompok',
        'luas_lahan_ha': 'total_luas_ha',
        'alokasi_poc_liter': 'total_poc_liter',
        'latitude': 'with_coordinates'
    }).reset_index()
    
    summary_kec_output = os.path.join(OUTPUT_DIR, "summary_by_kecamatan.csv")
    summary_kec.to_csv(summary_kec_output, index=False, encoding='utf-8-sig')
    log(f"  Created: summary_by_kecamatan.csv")
    
    # =========================================
    # PHASE 6: Create GeoJSON for Map
    # =========================================
    log("\nPhase 6: Creating GeoJSON for map...")
    
    # Filter to records with valid coordinates
    valid_geo = webapp_data[
        (webapp_data['latitude'].notna()) & 
        (webapp_data['longitude'].notna()) &
        (webapp_data['coord_quality'] == 'valid')
    ].copy()
    
    features = []
    for _, row in valid_geo.iterrows():
        feature = {
            "type": "Feature",
            "geometry": {
                "type": "Point",
                "coordinates": [row['longitude'], row['latitude']]
            },
            "properties": {
                "id": int(row['id']),
                "kelompok_tani": row['kelompok_tani'],
                "ketua": row['ketua'],
                "kabupaten": row['kabupaten'],
                "kecamatan": row['kecamatan'],
                "desa": row['desa'],
                "luas_lahan_ha": row['luas_lahan_ha'] if pd.notna(row['luas_lahan_ha']) else 0,
                "alokasi_poc_liter": row['alokasi_poc_liter'] if pd.notna(row['alokasi_poc_liter']) else 0,
                "customer_value": row['customer_value']
            }
        }
        features.append(feature)
    
    geojson = {
        "type": "FeatureCollection",
        "features": features
    }
    
    geojson_output = os.path.join(OUTPUT_DIR, "cpcl_locations.geojson")
    with open(geojson_output, 'w', encoding='utf-8') as f:
        json.dump(geojson, f, indent=2, ensure_ascii=False)
    log(f"  Created: cpcl_locations.geojson ({len(features)} points)")
    
    # =========================================
    # PHASE 7: Create Supabase SQL
    # =========================================
    log("\nPhase 7: Creating Supabase SQL schema...")
    
    sql_schema = '''-- CPCL Database Schema for Supabase
-- Created: {timestamp}

-- Enable PostGIS extension for geographic data
CREATE EXTENSION IF NOT EXISTS postgis;

-- Main CPCL table
CREATE TABLE IF NOT EXISTS cpcl_data (
    id SERIAL PRIMARY KEY,
    no INTEGER,
    kabupaten VARCHAR(100) NOT NULL,
    kecamatan VARCHAR(100) NOT NULL,
    desa VARCHAR(100) NOT NULL,
    kelompok_tani VARCHAR(200) NOT NULL,
    ketua VARCHAR(200),
    nik VARCHAR(20),
    simluhta VARCHAR(10),
    phone VARCHAR(20),
    latitude DECIMAL(10, 7),
    longitude DECIMAL(10, 7),
    coord_quality VARCHAR(20),
    komoditi VARCHAR(50) DEFAULT 'Padi',
    luas_lahan_ha DECIMAL(10, 2),
    alokasi_poc_liter DECIMAL(10, 2),
    customer_value DECIMAL(10, 2),
    location GEOGRAPHY(POINT, 4326),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create spatial index
CREATE INDEX idx_cpcl_location ON cpcl_data USING GIST(location);

-- Create other indexes for common queries
CREATE INDEX idx_cpcl_kabupaten ON cpcl_data(kabupaten);
CREATE INDEX idx_cpcl_kecamatan ON cpcl_data(kecamatan);
CREATE INDEX idx_cpcl_desa ON cpcl_data(desa);

-- Trigger to update location geography from lat/lon
CREATE OR REPLACE FUNCTION update_cpcl_location()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.latitude IS NOT NULL AND NEW.longitude IS NOT NULL THEN
        NEW.location = ST_SetSRID(ST_MakePoint(NEW.longitude, NEW.latitude), 4326)::geography;
    END IF;
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trigger_update_cpcl_location
    BEFORE INSERT OR UPDATE ON cpcl_data
    FOR EACH ROW
    EXECUTE FUNCTION update_cpcl_location();

-- Summary view by Kabupaten
CREATE OR REPLACE VIEW v_summary_kabupaten AS
SELECT 
    kabupaten,
    COUNT(*) as total_kelompok,
    SUM(luas_lahan_ha) as total_luas_ha,
    SUM(alokasi_poc_liter) as total_poc_liter,
    COUNT(CASE WHEN latitude IS NOT NULL THEN 1 END) as with_coordinates,
    COUNT(CASE WHEN phone IS NOT NULL THEN 1 END) as with_phone,
    AVG(customer_value) as avg_customer_value
FROM cpcl_data
GROUP BY kabupaten
ORDER BY total_kelompok DESC;

-- Summary view by Kecamatan
CREATE OR REPLACE VIEW v_summary_kecamatan AS
SELECT 
    kabupaten,
    kecamatan,
    COUNT(*) as total_kelompok,
    SUM(luas_lahan_ha) as total_luas_ha,
    SUM(alokasi_poc_liter) as total_poc_liter,
    COUNT(CASE WHEN latitude IS NOT NULL THEN 1 END) as with_coordinates
FROM cpcl_data
GROUP BY kabupaten, kecamatan
ORDER BY kabupaten, total_kelompok DESC;

-- Enable Row Level Security
ALTER TABLE cpcl_data ENABLE ROW LEVEL SECURITY;

-- Policy for public read access
CREATE POLICY "Allow public read access" ON cpcl_data
    FOR SELECT USING (true);

-- Grant permissions
GRANT SELECT ON cpcl_data TO anon;
GRANT SELECT ON v_summary_kabupaten TO anon;
GRANT SELECT ON v_summary_kecamatan TO anon;
'''.format(timestamp=datetime.now().isoformat())
    
    sql_output = os.path.join(OUTPUT_DIR, "supabase_schema.sql")
    with open(sql_output, 'w', encoding='utf-8') as f:
        f.write(sql_schema)
    log(f"  Created: supabase_schema.sql")
    
    # =========================================
    # Final Summary
    # =========================================
    print()
    log("=" * 60)
    log("PROCESSING COMPLETE!")
    log("=" * 60)
    
    print(f"\n📊 Data Summary:")
    print(f"   Total Records: {len(df)}")
    print(f"   Valid Coordinates: {valid_coords} ({valid_coords/len(df)*100:.1f}%)")
    print(f"   Valid Phone Numbers: {valid_phones} ({valid_phones/len(df)*100:.1f}%)")
    print(f"   Unique Kabupaten: {df['Kabupaten/Kota'].nunique()}")
    print(f"   Unique Kecamatan: {df['Kecamatan'].nunique()}")
    print(f"   Unique Desa: {df['Desa'].nunique()}")
    
    print(f"\n📁 Output Files:")
    for f in sorted(os.listdir(OUTPUT_DIR)):
        size = os.path.getsize(os.path.join(OUTPUT_DIR, f))
        print(f"   {f} ({size:,} bytes)")
    
    print(f"\n✅ Facebook Custom Audience CSV ready with {len(fb_audience_valid)} valid records!")
    print(f"✅ Web app data ready with {len(valid_geo)} mappable locations!")
    
    return df, webapp_data, fb_audience_valid


if __name__ == "__main__":
    df, webapp_data, fb_audience = process_cpcl_data()
