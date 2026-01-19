"""
CPCL PDF Data Extractor v2.0 - IMPROVED VERSION
===============================================
This version fixes the critical data type inference issue where numeric values
(NIK, phone numbers, coordinates, etc.) were incorrectly converted to datetime.

Following Context7 best practices for:
- pdfplumber: Table extraction with proper settings
- pandas: Data manipulation WITHOUT automatic type inference
- Clean, normalized, ready-to-use data export
"""

import pdfplumber
import pandas as pd
import numpy as np
import json
import re
import os
from collections import defaultdict
from datetime import datetime

# Configuration
PDF_PATH = r"D:\CPCL\CPCL.pdf"
OUTPUT_DIR = r"D:\CPCL\extracted_data_v2"

# Create output directory
os.makedirs(OUTPUT_DIR, exist_ok=True)

def safe_json_serializable(obj):
    """Convert numpy types to Python native types for JSON serialization"""
    if isinstance(obj, (np.integer, np.int64, np.int32)):
        return int(obj)
    elif isinstance(obj, (np.floating, np.float64, np.float32)):
        return float(obj)
    elif isinstance(obj, np.ndarray):
        return obj.tolist()
    elif isinstance(obj, pd.Timestamp):
        return obj.isoformat()
    elif pd.isna(obj):
        return None
    return obj

def convert_dict_for_json(d):
    """Recursively convert dictionary values to JSON-serializable types"""
    if isinstance(d, dict):
        return {k: convert_dict_for_json(v) for k, v in d.items()}
    elif isinstance(d, list):
        return [convert_dict_for_json(item) for item in d]
    else:
        return safe_json_serializable(d)

class CPCLExtractorV2:
    def __init__(self, pdf_path, output_dir):
        self.pdf_path = pdf_path
        self.output_dir = output_dir
        self.metadata = {}
        self.tables = []
        self.all_data = []
        
        # Expected CPCL column structure (Indonesian agricultural data)
        self.expected_columns = [
            'No', 'Kabupaten/Kota', 'Kecamatan', 'Desa', 
            'Kelompok Tani/Gapoktan', 'Ketua', 'NIK', 
            'Terdaftar di SIMLUHTA', 'No Handphone', 
            'Latitude', 'Longitude',
            'Komoditi', 'Luas Lahan (Ha)', 'Alokasi POC (liter)'
        ]
        
        # Columns that should NEVER be converted to datetime
        self.string_columns = [
            'NIK', 'No Handphone', 'Titik Koordinat', 'Latitude', 'Longitude',
            'Kabupaten/Kota', 'Kecamatan', 'Desa', 'Kelompok Tani/Gapoktan',
            'Ketua', 'Komoditi', 'Terdaftar di SIMLUHTA', 'No'
        ]
        
        # Numeric columns (decimal values)
        self.numeric_columns = ['Luas Lahan (Ha)', 'Alokasi POC (liter)']
        
    def log(self, message):
        """Print log message with timestamp"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"[{timestamp}] {message}")
        
    def extract_tables_raw(self):
        """Extract tables WITHOUT any automatic type conversion"""
        self.log("Phase 1: Extracting raw tables from PDF...")
        
        with pdfplumber.open(self.pdf_path) as pdf:
            self.metadata['total_pages'] = len(pdf.pages)
            self.metadata['extraction_date'] = datetime.now().isoformat()
            
            for page_num, page in enumerate(pdf.pages, 1):
                self.log(f"  Processing page {page_num}/{len(pdf.pages)}...")
                
                # Extract tables using 'lines' strategy (most reliable for this data)
                tables = page.extract_tables(table_settings={
                    "vertical_strategy": "lines",
                    "horizontal_strategy": "lines",
                    "snap_tolerance": 3,
                    "join_tolerance": 3,
                })
                
                for table_idx, table in enumerate(tables):
                    if table and len(table) > 1:  # Has header + data
                        self.tables.append({
                            'page': page_num,
                            'table_index': table_idx + 1,
                            'raw_data': table,
                            'row_count': len(table),
                            'col_count': len(table[0]) if table else 0
                        })
                        
        self.log(f"  Extracted {len(self.tables)} tables from {self.metadata['total_pages']} pages")
        return self.tables
    
    def clean_cell_value(self, value):
        """Clean a single cell value - preserve as string"""
        if value is None:
            return ''
        
        # Convert to string and clean whitespace
        value = str(value).strip()
        
        # Remove multiple spaces
        value = re.sub(r'\s+', ' ', value)
        
        # Remove newlines within cells
        value = value.replace('\n', ' ')
        
        return value
    
    def normalize_header(self, header_row):
        """Normalize header names"""
        normalized = []
        for h in header_row:
            h = self.clean_cell_value(h)
            # Fix common OCR/extraction issues
            h = h.replace('N ', ' ')  # Fix "SIMLUHTA N" -> "SIMLUHTA"
            h = h.replace('  ', ' ')
            normalized.append(h.strip())
        return normalized
    
    def process_coordinate_columns(self, df):
        """Process coordinate columns - split if combined or fix naming"""
        # Check if we have a combined "Titik Koordinat" column or separate Lat/Long
        columns = df.columns.tolist()
        
        # Look for coordinate-related columns
        coord_cols = [c for c in columns if 'koordinat' in c.lower() or 'titik' in c.lower()]
        
        if coord_cols:
            self.log(f"    Found coordinate column(s): {coord_cols}")
            
        # Check for unnamed columns that might be lat/long
        unnamed = [c for c in columns if c.startswith('Unnamed') or c == '']
        
        return df
    
    def process_tables(self):
        """Process all tables into clean DataFrames"""
        self.log("Phase 2: Processing and cleaning tables...")
        
        processed_tables = []
        
        for table_info in self.tables:
            raw_data = table_info['raw_data']
            page = table_info['page']
            table_idx = table_info['table_index']
            
            if len(raw_data) < 2:
                continue
                
            # First row is header
            header = self.normalize_header(raw_data[0])
            
            # Clean all data rows - keep everything as strings initially
            data_rows = []
            for row in raw_data[1:]:
                cleaned_row = [self.clean_cell_value(cell) for cell in row]
                # Skip completely empty rows
                if any(cell for cell in cleaned_row):
                    data_rows.append(cleaned_row)
            
            if not data_rows:
                continue
                
            # Create DataFrame with string dtype to prevent auto-conversion
            df = pd.DataFrame(data_rows, columns=header, dtype=str)
            
            # Replace empty strings with proper NaN
            df = df.replace('', np.nan)
            
            # Remove completely empty columns
            df = df.dropna(axis=1, how='all')
            
            # Remove completely empty rows
            df = df.dropna(axis=0, how='all')
            
            # Process coordinates if needed
            df = self.process_coordinate_columns(df)
            
            processed_tables.append({
                'page': page,
                'table_index': table_idx,
                'dataframe': df,
                'row_count': len(df),
                'col_count': len(df.columns),
                'columns': df.columns.tolist()
            })
            
            self.log(f"    Page {page} Table {table_idx}: {len(df)} rows, {len(df.columns)} columns")
        
        self.processed_tables = processed_tables
        return processed_tables
    
    def smart_type_conversion(self, df):
        """Apply smart type conversion - carefully convert only safe columns"""
        df_typed = df.copy()
        
        for col in df_typed.columns:
            col_lower = col.lower()
            
            # Skip columns that should remain as strings
            skip_keywords = ['nik', 'handphone', 'phone', 'hp', 'koordinat', 
                           'latitude', 'longitude', 'lat', 'long', 'titik']
            
            if any(kw in col_lower for kw in skip_keywords):
                # Keep as string but clean up
                df_typed[col] = df_typed[col].astype(str).replace('nan', '')
                continue
            
            # Try numeric conversion only for specific columns
            if any(kw in col_lower for kw in ['luas', 'alokasi', 'area', 'liter', 'ha']):
                try:
                    # Extract numeric values
                    df_typed[col] = pd.to_numeric(
                        df_typed[col].astype(str).str.replace(',', '.').str.extract(r'([\d.]+)', expand=False),
                        errors='coerce'
                    )
                except:
                    pass
            elif col == 'No':
                try:
                    df_typed[col] = pd.to_numeric(df_typed[col], errors='coerce').astype('Int64')
                except:
                    pass
                    
        return df_typed
    
    def export_individual_tables(self):
        """Export each table as individual CSV"""
        self.log("Phase 3: Exporting individual tables to CSV...")
        
        exported_files = []
        
        for table_info in self.processed_tables:
            page = table_info['page']
            table_idx = table_info['table_index']
            df = table_info['dataframe']
            
            filename = f"table_p{page}_t{table_idx}.csv"
            filepath = os.path.join(self.output_dir, filename)
            
            # Export as string to preserve all values
            df.to_csv(filepath, index=False, encoding='utf-8-sig')
            
            exported_files.append({
                'filename': filename,
                'page': page,
                'rows': len(df),
                'columns': len(df.columns)
            })
            
        self.log(f"  Exported {len(exported_files)} individual table files")
        return exported_files
    
    def combine_all_tables(self):
        """Combine all tables into a master dataset"""
        self.log("Phase 4: Combining all tables into master dataset...")
        
        all_dfs = []
        
        for table_info in self.processed_tables:
            df = table_info['dataframe'].copy()
            df['_source_page'] = table_info['page']
            df['_source_table'] = table_info['table_index']
            all_dfs.append(df)
        
        if not all_dfs:
            self.log("  WARNING: No tables to combine!")
            return None
            
        # Concatenate all DataFrames
        combined = pd.concat(all_dfs, ignore_index=True, sort=False)
        
        self.log(f"  Combined dataset: {len(combined)} rows, {len(combined.columns)} columns")
        
        # Export combined CSV
        combined_path = os.path.join(self.output_dir, "CPCL_all_data_combined.csv")
        combined.to_csv(combined_path, index=False, encoding='utf-8-sig')
        self.log(f"  Saved: CPCL_all_data_combined.csv")
        
        self.combined_data = combined
        return combined
    
    def create_normalized_datasets(self):
        """Create normalized, analysis-ready datasets"""
        self.log("Phase 5: Creating normalized datasets...")
        
        if not hasattr(self, 'combined_data') or self.combined_data is None:
            return
            
        df = self.combined_data.copy()
        
        # 1. Location Master Data
        self.log("  Creating location master data...")
        location_cols = ['Kabupaten/Kota', 'Kecamatan', 'Desa']
        available_loc_cols = [c for c in location_cols if c in df.columns]
        
        if available_loc_cols:
            locations = df[available_loc_cols].drop_duplicates().dropna(how='all')
            locations = locations.reset_index(drop=True)
            locations.index.name = 'location_id'
            locations.to_csv(os.path.join(self.output_dir, "master_locations.csv"), 
                           encoding='utf-8-sig')
            self.log(f"    Saved master_locations.csv ({len(locations)} unique locations)")
        
        # 2. Farmer Group Master Data
        self.log("  Creating farmer group master data...")
        group_cols = ['Kelompok Tani/Gapoktan', 'Ketua', 'Desa', 'Kecamatan', 'Kabupaten/Kota']
        available_group_cols = [c for c in group_cols if c in df.columns]
        
        if available_group_cols:
            groups = df[available_group_cols].drop_duplicates().dropna(subset=[available_group_cols[0]])
            groups = groups.reset_index(drop=True)
            groups.index.name = 'group_id'
            groups.to_csv(os.path.join(self.output_dir, "master_farmer_groups.csv"), 
                         encoding='utf-8-sig')
            self.log(f"    Saved master_farmer_groups.csv ({len(groups)} farmer groups)")
        
        # 3. Summary Statistics by Location
        self.log("  Creating summary statistics...")
        
        # Try to identify numeric columns for aggregation
        numeric_patterns = ['luas', 'alokasi', 'area', 'liter']
        potential_numeric = []
        
        for col in df.columns:
            if any(p in col.lower() for p in numeric_patterns):
                potential_numeric.append(col)
        
        if potential_numeric and 'Kecamatan' in df.columns:
            # Convert potential numeric columns
            df_stats = df.copy()
            for col in potential_numeric:
                df_stats[col] = pd.to_numeric(
                    df_stats[col].astype(str).str.replace(',', '.').str.extract(r'([\d.]+)', expand=False),
                    errors='coerce'
                )
            
            # Aggregate by Kecamatan
            agg_dict = {col: ['sum', 'mean', 'count'] for col in potential_numeric}
            summary = df_stats.groupby('Kecamatan').agg(agg_dict)
            summary.columns = ['_'.join(col).strip() for col in summary.columns.values]
            summary = summary.reset_index()
            summary.to_csv(os.path.join(self.output_dir, "summary_by_kecamatan.csv"), 
                          index=False, encoding='utf-8-sig')
            self.log(f"    Saved summary_by_kecamatan.csv")
            
            # Aggregate by Kabupaten/Kota
            if 'Kabupaten/Kota' in df.columns:
                summary_kab = df_stats.groupby('Kabupaten/Kota').agg(agg_dict)
                summary_kab.columns = ['_'.join(col).strip() for col in summary_kab.columns.values]
                summary_kab = summary_kab.reset_index()
                summary_kab.to_csv(os.path.join(self.output_dir, "summary_by_kabupaten.csv"), 
                                  index=False, encoding='utf-8-sig')
                self.log(f"    Saved summary_by_kabupaten.csv")
        
        # 4. Clean master data with proper columns
        self.log("  Creating clean master data file...")
        
        # Define preferred column order
        preferred_order = [
            'No', 'Kabupaten/Kota', 'Kecamatan', 'Desa', 
            'Kelompok Tani/Gapoktan', 'Ketua', 'NIK',
            'Terdaftar di SIMLUHTA', 'No Handphone',
            'Komoditi', 'Luas Lahan (Ha)', 'Alokasi POC (liter)'
        ]
        
        # Identify coordinate columns (may be split or combined)
        all_cols = df.columns.tolist()
        coord_cols = [c for c in all_cols if 'koordinat' in c.lower() or 
                     any(x in c.lower() for x in ['latitude', 'longitude', 'lat', 'long'])]
        
        # Also check for unnamed columns near coordinates (often lat/long split)
        unnamed_cols = [c for c in all_cols if 'Unnamed' in str(c) or c == '']
        
        # Build final column list
        final_cols = []
        for col in preferred_order:
            matching = [c for c in all_cols if col.lower() in c.lower() or c.lower() in col.lower()]
            if matching:
                final_cols.extend([m for m in matching if m not in final_cols])
        
        # Add coordinate columns
        for c in coord_cols:
            if c not in final_cols:
                final_cols.append(c)
        
        # Add source tracking columns
        for c in ['_source_page', '_source_table']:
            if c in all_cols and c not in final_cols:
                final_cols.append(c)
        
        # Create clean version with selected columns
        available_cols = [c for c in final_cols if c in df.columns]
        df_clean = df[available_cols].copy()
        
        # Remove meta columns for clean export
        clean_export = df_clean.drop(columns=['_source_page', '_source_table'], errors='ignore')
        clean_export.to_csv(os.path.join(self.output_dir, "CPCL_clean_master.csv"), 
                           index=False, encoding='utf-8-sig')
        self.log(f"    Saved CPCL_clean_master.csv ({len(clean_export)} rows)")
        
        return df_clean
    
    def create_excel_export(self):
        """Create comprehensive Excel export with multiple sheets"""
        self.log("Phase 6: Creating Excel workbook...")
        
        excel_path = os.path.join(self.output_dir, "CPCL_complete_workbook.xlsx")
        
        with pd.ExcelWriter(excel_path, engine='openpyxl') as writer:
            # Sheet 1: All Data
            if hasattr(self, 'combined_data') and self.combined_data is not None:
                self.combined_data.to_excel(writer, sheet_name='All_Data', index=False)
                self.log("    Added sheet: All_Data")
            
            # Sheet 2: Summary Info
            summary_info = pd.DataFrame({
                'Metric': ['Total Records', 'Total Pages', 'Total Tables', 'Extraction Date'],
                'Value': [
                    len(self.combined_data) if hasattr(self, 'combined_data') and self.combined_data is not None else 0,
                    self.metadata.get('total_pages', 0),
                    len(self.processed_tables),
                    self.metadata.get('extraction_date', '')
                ]
            })
            summary_info.to_excel(writer, sheet_name='Summary', index=False)
            self.log("    Added sheet: Summary")
            
            # Sheet 3-N: Individual tables (first 10)
            for i, table_info in enumerate(self.processed_tables[:10]):
                sheet_name = f"Page{table_info['page']}_Table{table_info['table_index']}"
                table_info['dataframe'].to_excel(writer, sheet_name=sheet_name, index=False)
            
            if len(self.processed_tables) > 10:
                self.log(f"    Added sheets for first 10 tables (of {len(self.processed_tables)})")
            else:
                self.log(f"    Added sheets for all {len(self.processed_tables)} tables")
        
        self.log(f"  Saved: CPCL_complete_workbook.xlsx")
        return excel_path
    
    def generate_quality_report(self):
        """Generate data quality assessment report"""
        self.log("Phase 7: Generating data quality report...")
        
        if not hasattr(self, 'combined_data') or self.combined_data is None:
            return
            
        df = self.combined_data
        
        report = {
            'summary': {
                'total_records': int(len(df)),
                'total_columns': int(len(df.columns)),
                'extraction_date': self.metadata.get('extraction_date', ''),
                'source_pages': int(self.metadata.get('total_pages', 0))
            },
            'column_analysis': {},
            'data_completeness': {},
            'quality_scores': {}
        }
        
        for col in df.columns:
            if col.startswith('_'):
                continue
                
            col_data = df[col]
            non_null = col_data.notna().sum()
            total = len(col_data)
            unique = col_data.nunique()
            
            report['column_analysis'][col] = {
                'non_null_count': int(non_null),
                'null_count': int(total - non_null),
                'unique_values': int(unique),
                'completeness_pct': round(float(non_null / total * 100), 2) if total > 0 else 0,
                'sample_values': [str(v) for v in col_data.dropna().head(3).tolist()]
            }
            
            report['data_completeness'][col] = round(float(non_null / total * 100), 2) if total > 0 else 0
        
        # Calculate overall quality score
        completeness_scores = list(report['data_completeness'].values())
        overall_completeness = sum(completeness_scores) / len(completeness_scores) if completeness_scores else 0
        
        report['quality_scores'] = {
            'overall_completeness': round(overall_completeness, 2),
            'columns_with_100_pct': int(sum(1 for s in completeness_scores if s == 100)),
            'columns_with_missing': int(sum(1 for s in completeness_scores if s < 100))
        }
        
        # Save report
        report_path = os.path.join(self.output_dir, "data_quality_report.json")
        with open(report_path, 'w', encoding='utf-8') as f:
            json.dump(convert_dict_for_json(report), f, indent=2, ensure_ascii=False)
        
        self.log(f"  Quality Score: {report['quality_scores']['overall_completeness']}%")
        self.log(f"  Saved: data_quality_report.json")
        
        return report
    
    def extract_text_content(self):
        """Extract full text content for reference"""
        self.log("Phase 8: Extracting full text content...")
        
        with pdfplumber.open(self.pdf_path) as pdf:
            full_text = []
            
            for page_num, page in enumerate(pdf.pages, 1):
                text = page.extract_text()
                if text:
                    full_text.append(f"=== PAGE {page_num} ===\n{text}\n")
        
        text_path = os.path.join(self.output_dir, "full_text_extract.txt")
        with open(text_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(full_text))
        
        self.log(f"  Saved: full_text_extract.txt")
        return text_path
    
    def run(self):
        """Execute the complete extraction pipeline"""
        print("=" * 60)
        print("CPCL PDF Data Extractor v2.0")
        print("=" * 60)
        print(f"Source: {self.pdf_path}")
        print(f"Output: {self.output_dir}")
        print("=" * 60)
        print()
        
        try:
            # Phase 1: Extract raw tables
            self.extract_tables_raw()
            
            # Phase 2: Process and clean tables
            self.process_tables()
            
            # Phase 3: Export individual tables
            self.export_individual_tables()
            
            # Phase 4: Combine all tables
            self.combine_all_tables()
            
            # Phase 5: Create normalized datasets
            self.create_normalized_datasets()
            
            # Phase 6: Create Excel export
            self.create_excel_export()
            
            # Phase 7: Generate quality report
            report = self.generate_quality_report()
            
            # Phase 8: Extract text content
            self.extract_text_content()
            
            # Final Summary
            print()
            print("=" * 60)
            print("EXTRACTION COMPLETE!")
            print("=" * 60)
            print(f"✓ Tables extracted: {len(self.processed_tables)}")
            print(f"✓ Total records: {len(self.combined_data) if hasattr(self, 'combined_data') and self.combined_data is not None else 0}")
            print(f"✓ Data quality: {report['quality_scores']['overall_completeness']}%")
            print(f"✓ Output directory: {self.output_dir}")
            print()
            print("Generated files:")
            print("-" * 40)
            for f in sorted(os.listdir(self.output_dir)):
                size = os.path.getsize(os.path.join(self.output_dir, f))
                print(f"  {f} ({size:,} bytes)")
            print("=" * 60)
            
        except Exception as e:
            self.log(f"ERROR: {str(e)}")
            import traceback
            traceback.print_exc()
            raise


if __name__ == "__main__":
    extractor = CPCLExtractorV2(PDF_PATH, OUTPUT_DIR)
    extractor.run()
