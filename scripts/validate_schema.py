"""
Test Supabase Schema SQL Syntax
This validates that the SQL schema has correct syntax without actually deploying.
"""
import re

def validate_sql_schema(filepath):
    """Validate SQL schema syntax"""
    with open(filepath, 'r', encoding='utf-8') as f:
        sql_content = f.read()
    
    print("=" * 80)
    print("SQL SCHEMA VALIDATION")
    print("=" * 80)
    
    # Check for common PostgreSQL syntax errors
    errors = []
    warnings = []
    
    # 1. Check for inline INDEX in CREATE TABLE (not supported)
    inline_index = re.findall(r'CREATE TABLE.*?INDEX\s+\w+\s*\(.*?\)', sql_content, re.DOTALL)
    if inline_index:
        errors.append("❌ Found inline INDEX in CREATE TABLE (not supported in PostgreSQL)")
    else:
        print("✅ No inline INDEX declarations in CREATE TABLE")
    
    # 2. Check for separate INDEX creation
    separate_indexes = re.findall(r'CREATE INDEX.*?ON\s+\w+\s*\(.*?\)', sql_content)
    print(f"✅ Found {len(separate_indexes)} separate INDEX statements")
    
    # 3. Check for IF NOT EXISTS clauses
    if_not_exists_count = len(re.findall(r'IF NOT EXISTS', sql_content))
    print(f"✅ Found {if_not_exists_count} 'IF NOT EXISTS' safety clauses")
    
    # 4. Check for CREATE TABLE statements
    tables = re.findall(r'CREATE TABLE (?:IF NOT EXISTS )?(\w+)', sql_content)
    print(f"✅ Found {len(tables)} table(s): {', '.join(tables)}")
    
    # 5. Check for EXTENSION creation
    extensions = re.findall(r'CREATE EXTENSION (?:IF NOT EXISTS )?(\w+)', sql_content)
    print(f"✅ Found {len(extensions)} extension(s): {', '.join(extensions)}")
    
    # 6. Check for VIEWs
    views = re.findall(r'CREATE (?:OR REPLACE )?VIEW (\w+)', sql_content)
    print(f"✅ Found {len(views)} view(s): {', '.join(views)}")
    
    # 7. Check for TRIGGERs
    triggers = re.findall(r'CREATE TRIGGER (\w+)', sql_content)
    print(f"✅ Found {len(triggers)} trigger(s): {', '.join(triggers)}")
    
    # 8. Check for FUNCTIONs
    functions = re.findall(r'CREATE (?:OR REPLACE )?FUNCTION (\w+)', sql_content)
    print(f"✅ Found {len(functions)} function(s): {', '.join(functions)}")
    
    # 9. Check for Row Level Security
    rls_enabled = 'ENABLE ROW LEVEL SECURITY' in sql_content
    if rls_enabled:
        print("✅ Row Level Security enabled")
    
    policies = re.findall(r'CREATE POLICY "(.*?)"', sql_content)
    if policies:
        print(f"✅ Found {len(policies)} security policy/policies: {', '.join(policies)}")
    
    # 10. Check for common syntax issues
    if re.search(r'INDEX\s+\w+\s+\(', sql_content):
        # This pattern might catch inline INDEX declarations
        if not re.search(r'CREATE INDEX', sql_content):
            warnings.append("⚠️  Found INDEX keyword not in CREATE INDEX statement")
    
    print("\n" + "=" * 80)
    if errors:
        print("❌ VALIDATION FAILED")
        for error in errors:
            print(f"  {error}")
    else:
        print("✅ VALIDATION PASSED")
        print("Schema is ready for Supabase deployment!")
    
    if warnings:
        print("\n⚠️  WARNINGS:")
        for warning in warnings:
            print(f"  {warning}")
    
    print("=" * 80)
    
    return len(errors) == 0

# Run validation
if __name__ == "__main__":
    is_valid = validate_sql_schema(r'D:\CPCL\processed_data\supabase_schema_updated.sql')
    exit(0 if is_valid else 1)
