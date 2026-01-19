"""Test the parse_coordinate function with specific examples"""
import pandas as pd
import re

# Copy the parse_coordinate function from cpcl_data_processor.py
def parse_coordinate(coord_str):
    """
    Parse various coordinate formats to decimal degrees using pandas best practices.
    """
    if pd.isna(coord_str) or coord_str == '' or coord_str is None:
        return None
    
    # Convert to string and normalize
    coord_str = str(coord_str).strip()
    
    # AGGRESSIVE PRE-CLEANING
    coord_str = coord_str.replace("'", "'").replace('"', '"').replace('`', "'").replace(''', "'").replace(''', "'")
    coord_str = re.sub(r'[\'\"′″`]', '', coord_str)
    coord_str = re.sub(r'-\s+', '-', coord_str)
    coord_str = re.sub(r'\s*,\s*', ',', coord_str)
    
    # Extract ONLY the first coordinate value before any extra text
    first_coord = re.match(r'^(-?\d+[°,.]?\d*[′,.]?\d*[″,.]?\d*)', coord_str)
    if first_coord:
        coord_str = first_coord.group(1)
    
    coord_str = coord_str.rstrip(',').rstrip('.')
    coord_str = coord_str.strip("'\"`,. ")
    
    if not coord_str or coord_str == '-' or coord_str == '.' or len(coord_str) < 1:
        return None
    
    try:
        # PATTERN 0: Detect obviously corrupt large numbers
        if len(coord_str.replace('-', '').replace('.', '').replace(',', '')) > 12:
            return None
        
        # PATTERN 1: Simple decimal with SIGNED numbers only
        simple_decimal_signed = re.match(r'^(-\d+)[,.](\d+)$', coord_str)
        if simple_decimal_signed:
            whole = simple_decimal_signed.group(1)
            decimal = simple_decimal_signed.group(2)
            result = float(f"{whole}.{decimal}")
            if -11 <= result <= 6:
                return result
            return None
        
        # PATTERN 1.5: Positive number without sign
        positive_decimal = re.match(r'^(\d{1,3})[,.](\d+)$', coord_str)
        if positive_decimal:
            whole = positive_decimal.group(1)
            decimal = positive_decimal.group(2)
            value = float(f"{whole}.{decimal}")
            if 0 <= value <= 11:
                return -value
            elif 95 <= value <= 141:
                return value
            return None
        
        # PATTERN 2: Pure integer
        pure_int = re.match(r'^(-?)(\d{5,})$', coord_str)
        if pure_int:
            sign = pure_int.group(1)
            digits = pure_int.group(2)
            
            if len(digits) >= 9:
                result = float(f"{sign}{digits[:3]}.{digits[3:]}")
            elif len(digits) == 8:
                result = float(f"{sign}{digits[:3]}.{digits[3:]}")
            elif len(digits) == 7:
                as_lat = float(f"{sign}{digits[0]}.{digits[1:]}")
                as_lon = float(f"{sign}{digits[:3]}.{digits[3:]}")
                if -11 <= as_lat <= 11:
                    return as_lat
                elif 95 <= as_lon <= 141:
                    return as_lon
                return None
            elif len(digits) == 6:
                as_lat = float(f"{sign}{digits[0]}.{digits[1:]}")
                if -11 <= as_lat <= 11:
                    return as_lat
                as_lon = float(f"{sign}{digits[:3]}.{digits[3:]}")
                if 95 <= as_lon <= 141:
                    return as_lon
                return None
            elif len(digits) == 5:
                result = float(f"{sign}{digits[0]}.{digits[1:]}")
            else:
                result = float(f"{sign}{digits[:2]}.{digits[2:]}")
            
            if -11 <= result <= 11 or 95 <= result <= 141:
                return result
            return None
    
    except (ValueError, TypeError, AttributeError) as e:
        pass
    
    return None

# Test cases
test_cases = [
    ('7,12503', 'Should be -7.12503'),
    ('7,0910', 'Should be -7.0910'),
    ('-7127842', 'Should be -7.127842'),
    ('108,4257', 'Should be 108.4257'),
    ('108°33626', 'Corrupted DMS'),
    ('-7,456864982112520', 'Too many digits'),
    ('1084,0999', 'Should be 108.40999?'),
]

print("Testing parse_coordinate function:")
print("=" * 80)
for test_input, expected in test_cases:
    result = parse_coordinate(test_input)
    result_str = str(result) if result is not None else "None"
    print(f"Input: '{test_input:20s}' → Output: {result_str:12s} | {expected}")
print("=" * 80)
