"""
CPCL PDF Deep Extraction and Analysis Tool
==========================================
This script performs comprehensive data extraction from CPCL.pdf including:
- Full text extraction with layout preservation
- Table detection and extraction
- Data normalization and cleaning
- Export to multiple formats (CSV, JSON, Excel)
"""

import pdfplumber
import pandas as pd
import numpy as np
import re
import json
import os
from collections import OrderedDict
from datetime import datetime

# Configuration
PDF_PATH = "CPCL.pdf"
OUTPUT_DIR = "extracted_data"

def ensure_output_dir():
    """Create output directory if it doesn't exist."""
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)
    print(f"✓ Output directory ready: {OUTPUT_DIR}")

def analyze_pdf_structure(pdf_path):
    """Analyze PDF structure and return comprehensive metadata."""
    print("\n" + "="*60)
    print("PHASE 1: PDF STRUCTURE ANALYSIS")
    print("="*60)
    
    with pdfplumber.open(pdf_path) as pdf:
        metadata = {
            "filename": os.path.basename(pdf_path),
            "total_pages": len(pdf.pages),
            "metadata": pdf.metadata if pdf.metadata else {},
            "pages_analysis": []
        }
        
        print(f"\n📄 File: {metadata['filename']}")
        print(f"📑 Total Pages: {metadata['total_pages']}")
        print(f"📋 PDF Metadata: {metadata['metadata']}")
        
        for i, page in enumerate(pdf.pages):
            page_info = {
                "page_number": i + 1,
                "width": page.width,
                "height": page.height,
                "char_count": len(page.chars) if page.chars else 0,
                "word_count": len(page.extract_words()) if page.extract_words() else 0,
                "table_count": len(page.find_tables()) if page.find_tables() else 0,
                "line_count": len(page.lines) if page.lines else 0,
                "rect_count": len(page.rects) if page.rects else 0,
                "image_count": len(page.images) if page.images else 0,
            }
            metadata["pages_analysis"].append(page_info)
            
            print(f"\n  Page {i+1}:")
            print(f"    - Dimensions: {page_info['width']} x {page_info['height']}")
            print(f"    - Characters: {page_info['char_count']}")
            print(f"    - Words: {page_info['word_count']}")
            print(f"    - Tables detected: {page_info['table_count']}")
            print(f"    - Lines: {page_info['line_count']}")
            print(f"    - Rectangles: {page_info['rect_count']}")
            print(f"    - Images: {page_info['image_count']}")
    
    return metadata

def extract_full_text(pdf_path):
    """Extract all text from PDF with layout preservation."""
    print("\n" + "="*60)
    print("PHASE 2: FULL TEXT EXTRACTION")
    print("="*60)
    
    all_text = []
    all_text_layout = []
    
    with pdfplumber.open(pdf_path) as pdf:
        for i, page in enumerate(pdf.pages):
            # Simple text extraction
            text = page.extract_text()
            if text:
                all_text.append(f"--- PAGE {i+1} ---\n{text}")
            
            # Layout-preserved text extraction
            text_layout = page.extract_text(layout=True)
            if text_layout:
                all_text_layout.append(f"--- PAGE {i+1} ---\n{text_layout}")
            
            print(f"  ✓ Page {i+1} text extracted ({len(text) if text else 0} chars)")
    
    full_text = "\n\n".join(all_text)
    full_text_layout = "\n\n".join(all_text_layout)
    
    # Save raw text
    with open(f"{OUTPUT_DIR}/raw_text.txt", "w", encoding="utf-8") as f:
        f.write(full_text)
    print(f"  📝 Saved: {OUTPUT_DIR}/raw_text.txt")
    
    with open(f"{OUTPUT_DIR}/raw_text_layout.txt", "w", encoding="utf-8") as f:
        f.write(full_text_layout)
    print(f"  📝 Saved: {OUTPUT_DIR}/raw_text_layout.txt")
    
    return full_text, full_text_layout

def extract_all_tables(pdf_path):
    """Extract all tables from PDF using multiple strategies."""
    print("\n" + "="*60)
    print("PHASE 3: TABLE EXTRACTION")
    print("="*60)
    
    all_tables = []
    
    # Table extraction strategies
    strategies = [
        {"name": "lines", "vertical_strategy": "lines", "horizontal_strategy": "lines"},
        {"name": "text", "vertical_strategy": "text", "horizontal_strategy": "text"},
        {"name": "mixed", "vertical_strategy": "lines", "horizontal_strategy": "text"},
    ]
    
    with pdfplumber.open(pdf_path) as pdf:
        for i, page in enumerate(pdf.pages):
            print(f"\n  Processing Page {i+1}...")
            
            # Try default extraction first
            tables = page.find_tables()
            if tables:
                print(f"    Found {len(tables)} table(s)")
                
                for j, table in enumerate(tables):
                    table_data = table.extract()
                    if table_data:
                        all_tables.append({
                            "page": i + 1,
                            "table_index": j + 1,
                            "bbox": table.bbox,
                            "rows": len(table_data),
                            "cols": len(table_data[0]) if table_data else 0,
                            "data": table_data,
                            "strategy": "default"
                        })
                        print(f"    ✓ Table {j+1}: {len(table_data)} rows x {len(table_data[0]) if table_data else 0} cols")
            
            # Try with different strategies if no tables found
            if not tables:
                for strategy in strategies:
                    try:
                        settings = {
                            "vertical_strategy": strategy["vertical_strategy"],
                            "horizontal_strategy": strategy["horizontal_strategy"],
                            "snap_tolerance": 5,
                            "join_tolerance": 5
                        }
                        tables = page.extract_tables(table_settings=settings)
                        if tables:
                            for j, table_data in enumerate(tables):
                                if table_data and len(table_data) > 1:
                                    all_tables.append({
                                        "page": i + 1,
                                        "table_index": j + 1,
                                        "rows": len(table_data),
                                        "cols": len(table_data[0]) if table_data else 0,
                                        "data": table_data,
                                        "strategy": strategy["name"]
                                    })
                                    print(f"    ✓ Table {j+1} (strategy: {strategy['name']}): {len(table_data)} rows")
                            break
                    except Exception as e:
                        continue
    
    print(f"\n  📊 Total tables extracted: {len(all_tables)}")
    return all_tables

def extract_words_with_attributes(pdf_path):
    """Extract words with font information for identifying headers, sections, etc."""
    print("\n" + "="*60)
    print("PHASE 4: WORD-LEVEL EXTRACTION WITH ATTRIBUTES")
    print("="*60)
    
    all_words = []
    
    with pdfplumber.open(pdf_path) as pdf:
        for i, page in enumerate(pdf.pages):
            words = page.extract_words(extra_attrs=["fontname", "size"])
            for word in words:
                word["page"] = i + 1
                all_words.append(word)
            print(f"  ✓ Page {i+1}: {len(words)} words extracted")
    
    # Convert to DataFrame for analysis
    if all_words:
        words_df = pd.DataFrame(all_words)
        
        # Analyze font sizes to identify structure
        if 'size' in words_df.columns:
            size_stats = words_df['size'].describe()
            print(f"\n  Font Size Statistics:")
            print(f"    - Min: {size_stats['min']:.2f}")
            print(f"    - Max: {size_stats['max']:.2f}")
            print(f"    - Mean: {size_stats['mean']:.2f}")
            
            # Identify potential headers (larger text)
            threshold = size_stats['75%']
            potential_headers = words_df[words_df['size'] > threshold]
            print(f"    - Potential headers (size > {threshold:.2f}): {len(potential_headers)} words")
        
        words_df.to_csv(f"{OUTPUT_DIR}/words_with_attributes.csv", index=False)
        print(f"  📝 Saved: {OUTPUT_DIR}/words_with_attributes.csv")
        
        return words_df
    
    return None

def normalize_table_data(table_data, table_info):
    """Normalize and clean table data."""
    if not table_data or len(table_data) < 2:
        return None
    
    # Clean the data
    cleaned_data = []
    for row in table_data:
        cleaned_row = []
        for cell in row:
            if cell is None:
                cleaned_row.append("")
            else:
                # Clean cell content
                cell_str = str(cell).strip()
                # Remove excessive whitespace
                cell_str = re.sub(r'\s+', ' ', cell_str)
                # Remove newlines within cells
                cell_str = cell_str.replace('\n', ' ')
                cleaned_row.append(cell_str)
        cleaned_data.append(cleaned_row)
    
    # Try to identify headers
    potential_headers = cleaned_data[0]
    data_rows = cleaned_data[1:]
    
    # Create DataFrame
    try:
        df = pd.DataFrame(data_rows, columns=potential_headers)
        
        # Data type inference and conversion
        for col in df.columns:
            # Try numeric conversion
            try:
                numeric_col = pd.to_numeric(df[col].str.replace(',', '').str.replace('%', ''), errors='coerce')
                if numeric_col.notna().sum() > len(df) * 0.5:  # More than 50% numeric
                    df[col] = numeric_col
            except:
                pass
            
            # Try date conversion
            try:
                date_col = pd.to_datetime(df[col], errors='coerce', infer_datetime_format=True)
                if date_col.notna().sum() > len(df) * 0.5:  # More than 50% dates
                    df[col] = date_col
            except:
                pass
        
        # Remove empty columns
        df = df.dropna(axis=1, how='all')
        
        # Remove empty rows
        df = df.dropna(axis=0, how='all')
        
        return df
    except Exception as e:
        print(f"    Warning: Could not normalize table: {e}")
        return pd.DataFrame(cleaned_data)

def normalize_text_data(text):
    """Normalize extracted text and identify key-value pairs."""
    print("\n" + "="*60)
    print("PHASE 5: TEXT NORMALIZATION AND KEY-VALUE EXTRACTION")
    print("="*60)
    
    # Remove excessive whitespace
    text = re.sub(r'\s+', ' ', text)
    
    # Patterns for common data structures
    patterns = {
        # Key: Value patterns
        "key_value_colon": re.compile(r'([A-Za-z][A-Za-z\s]+)\s*:\s*([^\n:]+)'),
        "key_value_equals": re.compile(r'([A-Za-z][A-Za-z\s]+)\s*=\s*([^\n=]+)'),
        # Date patterns
        "date_mdy": re.compile(r'\b(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})\b'),
        "date_ymd": re.compile(r'\b(\d{4}[/-]\d{1,2}[/-]\d{1,2})\b'),
        "date_text": re.compile(r'\b(\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{4})\b', re.I),
        # Number patterns
        "currency": re.compile(r'[\$₹€£]\s*[\d,]+(?:\.\d{2})?'),
        "percentage": re.compile(r'\d+(?:\.\d+)?\s*%'),
        "phone": re.compile(r'\b\d{3}[-.\s]?\d{3}[-.\s]?\d{4}\b'),
        # Email pattern
        "email": re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'),
    }
    
    extracted_data = {}
    
    for pattern_name, pattern in patterns.items():
        matches = pattern.findall(text)
        if matches:
            extracted_data[pattern_name] = matches
            print(f"  ✓ Found {len(matches)} {pattern_name} matches")
    
    # Extract key-value pairs
    key_value_pairs = {}
    for match in patterns["key_value_colon"].findall(text):
        key = match[0].strip()
        value = match[1].strip()
        if len(key) < 50 and len(value) < 200:  # Filter out noise
            key_value_pairs[key] = value
    
    if key_value_pairs:
        kv_df = pd.DataFrame(list(key_value_pairs.items()), columns=['Key', 'Value'])
        kv_df.to_csv(f"{OUTPUT_DIR}/key_value_pairs.csv", index=False)
        print(f"  📝 Saved {len(key_value_pairs)} key-value pairs to key_value_pairs.csv")
    
    return extracted_data, key_value_pairs

def extract_lines_sections(pdf_path):
    """Extract text lines and identify sections."""
    print("\n" + "="*60)
    print("PHASE 6: LINE AND SECTION EXTRACTION")
    print("="*60)
    
    all_lines = []
    sections = []
    current_section = None
    
    with pdfplumber.open(pdf_path) as pdf:
        for i, page in enumerate(pdf.pages):
            lines = page.extract_text_lines()
            
            for line in lines:
                line_info = {
                    "page": i + 1,
                    "text": line["text"],
                    "x0": line["x0"],
                    "top": line["top"],
                    "x1": line["x1"],
                    "bottom": line["bottom"],
                    "char_count": len(line.get("chars", []))
                }
                all_lines.append(line_info)
                
                # Detect section headers (usually left-aligned, possibly uppercase or larger)
                text = line["text"].strip()
                if text and (text.isupper() or 
                            (len(text) < 100 and line["x0"] < 100 and 
                             not text.endswith(('.', ',', ';')))):
                    # Potential section header
                    if current_section:
                        sections.append(current_section)
                    current_section = {
                        "title": text,
                        "page": i + 1,
                        "content": []
                    }
                elif current_section:
                    current_section["content"].append(text)
            
            print(f"  ✓ Page {i+1}: {len(lines)} lines extracted")
    
    if current_section:
        sections.append(current_section)
    
    # Save lines
    lines_df = pd.DataFrame(all_lines)
    lines_df.to_csv(f"{OUTPUT_DIR}/all_lines.csv", index=False)
    print(f"  📝 Saved: {OUTPUT_DIR}/all_lines.csv")
    
    # Save sections
    if sections:
        sections_df = pd.DataFrame([
            {"Section": s["title"], "Page": s["page"], "Content": " ".join(s["content"][:500])}
            for s in sections
        ])
        sections_df.to_csv(f"{OUTPUT_DIR}/sections.csv", index=False)
        print(f"  📝 Saved: {OUTPUT_DIR}/sections.csv ({len(sections)} sections)")
    
    return all_lines, sections

def process_and_export_tables(tables):
    """Process all tables and export to various formats."""
    print("\n" + "="*60)
    print("PHASE 7: TABLE PROCESSING AND EXPORT")
    print("="*60)
    
    all_dataframes = []
    
    for idx, table_info in enumerate(tables):
        df = normalize_table_data(table_info["data"], table_info)
        
        if df is not None and not df.empty:
            # Add metadata columns
            df_with_meta = df.copy()
            df_with_meta.insert(0, '_source_page', table_info["page"])
            df_with_meta.insert(1, '_table_index', table_info["table_index"])
            
            all_dataframes.append(df_with_meta)
            
            # Export individual table
            filename_base = f"table_p{table_info['page']}_t{table_info['table_index']}"
            
            # CSV export
            df.to_csv(f"{OUTPUT_DIR}/{filename_base}.csv", index=False)
            
            print(f"  ✓ Table {idx+1}: Page {table_info['page']}, "
                  f"{len(df)} rows x {len(df.columns)} cols → {filename_base}.csv")
    
    # Create combined table if multiple tables exist
    if all_dataframes:
        # Try to combine similar tables
        combined_df = pd.concat(all_dataframes, ignore_index=True, sort=False)
        combined_df.to_csv(f"{OUTPUT_DIR}/all_tables_combined.csv", index=False)
        print(f"\n  📊 Combined all tables: {len(combined_df)} total rows")
        print(f"  📝 Saved: {OUTPUT_DIR}/all_tables_combined.csv")
        
        return combined_df
    
    return None

def create_master_export(metadata, tables, key_value_pairs, sections):
    """Create comprehensive master export files."""
    print("\n" + "="*60)
    print("PHASE 8: MASTER EXPORT GENERATION")
    print("="*60)
    
    # Create Excel workbook with multiple sheets
    excel_path = f"{OUTPUT_DIR}/CPCL_complete_extraction.xlsx"
    
    with pd.ExcelWriter(excel_path, engine='xlsxwriter') as writer:
        # Summary sheet
        summary_data = {
            "Property": ["Filename", "Total Pages", "Tables Extracted", "Sections Found"],
            "Value": [
                metadata["filename"],
                metadata["total_pages"],
                len(tables),
                len(sections) if sections else 0
            ]
        }
        pd.DataFrame(summary_data).to_excel(writer, sheet_name="Summary", index=False)
        
        # Page analysis sheet
        pd.DataFrame(metadata["pages_analysis"]).to_excel(writer, sheet_name="Page_Analysis", index=False)
        
        # Tables sheets
        for idx, table_info in enumerate(tables[:10]):  # Limit to first 10 tables
            df = normalize_table_data(table_info["data"], table_info)
            if df is not None and not df.empty:
                sheet_name = f"Table_P{table_info['page']}_T{table_info['table_index']}"[:31]
                df.to_excel(writer, sheet_name=sheet_name, index=False)
        
        # Key-Value pairs sheet
        if key_value_pairs:
            kv_df = pd.DataFrame(list(key_value_pairs.items()), columns=['Key', 'Value'])
            kv_df.to_excel(writer, sheet_name="Key_Value_Pairs", index=False)
        
        # Sections sheet
        if sections:
            sections_df = pd.DataFrame([
                {"Section": s["title"], "Page": s["page"], "Content": " ".join(s.get("content", [])[:200])}
                for s in sections[:50]  # Limit to 50 sections
            ])
            sections_df.to_excel(writer, sheet_name="Sections", index=False)
    
    print(f"  📝 Created master Excel file: {excel_path}")
    
    # Create JSON export
    json_export = {
        "metadata": metadata,
        "tables_summary": [
            {
                "page": t["page"],
                "table_index": t["table_index"],
                "rows": t["rows"],
                "cols": t["cols"],
                "strategy": t.get("strategy", "default")
            }
            for t in tables
        ],
        "key_value_pairs": key_value_pairs,
        "sections": [{"title": s["title"], "page": s["page"]} for s in (sections or [])]
    }
    
    with open(f"{OUTPUT_DIR}/CPCL_metadata.json", "w", encoding="utf-8") as f:
        json.dump(json_export, f, indent=2, default=str)
    print(f"  📝 Created JSON metadata: {OUTPUT_DIR}/CPCL_metadata.json")

def generate_data_quality_report(tables, key_value_pairs):
    """Generate data quality assessment report."""
    print("\n" + "="*60)
    print("PHASE 9: DATA QUALITY ASSESSMENT")
    print("="*60)
    
    report = {
        "timestamp": datetime.now().isoformat(),
        "tables_analysis": [],
        "overall_quality_score": 0
    }
    
    total_score = 0
    
    for idx, table_info in enumerate(tables):
        df = normalize_table_data(table_info["data"], table_info)
        if df is not None and not df.empty:
            table_quality = {
                "table_id": f"Page_{table_info['page']}_Table_{table_info['table_index']}",
                "rows": len(df),
                "columns": len(df.columns),
                "missing_values": df.isnull().sum().sum(),
                "missing_percentage": (df.isnull().sum().sum() / (len(df) * len(df.columns))) * 100,
                "duplicate_rows": df.duplicated().sum(),
                "column_types": {col: str(df[col].dtype) for col in df.columns}
            }
            
            # Calculate quality score (0-100)
            score = 100
            score -= min(50, table_quality["missing_percentage"])  # Penalize missing values
            score -= min(20, table_quality["duplicate_rows"])  # Penalize duplicates
            
            table_quality["quality_score"] = max(0, score)
            total_score += table_quality["quality_score"]
            
            report["tables_analysis"].append(table_quality)
            
            print(f"  Table {idx+1}: Quality Score = {table_quality['quality_score']:.1f}/100")
            print(f"    - Missing: {table_quality['missing_percentage']:.2f}%")
            print(f"    - Duplicates: {table_quality['duplicate_rows']}")
    
    if report["tables_analysis"]:
        report["overall_quality_score"] = total_score / len(report["tables_analysis"])
        print(f"\n  📊 Overall Data Quality Score: {report['overall_quality_score']:.1f}/100")
    
    # Save quality report
    with open(f"{OUTPUT_DIR}/data_quality_report.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print(f"  📝 Saved: {OUTPUT_DIR}/data_quality_report.json")
    
    return report

def main():
    """Main execution function."""
    print("\n" + "="*60)
    print("CPCL PDF DEEP EXTRACTION AND ANALYSIS")
    print("="*60)
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Ensure output directory exists
    ensure_output_dir()
    
    # Check if PDF exists
    if not os.path.exists(PDF_PATH):
        print(f"❌ ERROR: PDF file not found: {PDF_PATH}")
        return
    
    try:
        # Phase 1: Structure Analysis
        metadata = analyze_pdf_structure(PDF_PATH)
        
        # Phase 2: Full Text Extraction
        full_text, text_layout = extract_full_text(PDF_PATH)
        
        # Phase 3: Table Extraction
        tables = extract_all_tables(PDF_PATH)
        
        # Phase 4: Word-level Extraction
        words_df = extract_words_with_attributes(PDF_PATH)
        
        # Phase 5: Text Normalization
        extracted_patterns, key_value_pairs = normalize_text_data(full_text)
        
        # Phase 6: Line and Section Extraction
        lines, sections = extract_lines_sections(PDF_PATH)
        
        # Phase 7: Process and Export Tables
        combined_tables = process_and_export_tables(tables)
        
        # Phase 8: Master Export
        create_master_export(metadata, tables, key_value_pairs, sections)
        
        # Phase 9: Quality Report
        quality_report = generate_data_quality_report(tables, key_value_pairs)
        
        # Final Summary
        print("\n" + "="*60)
        print("EXTRACTION COMPLETE!")
        print("="*60)
        print(f"\n📁 All outputs saved to: {OUTPUT_DIR}/")
        print(f"\nGenerated Files:")
        for f in os.listdir(OUTPUT_DIR):
            file_path = os.path.join(OUTPUT_DIR, f)
            size = os.path.getsize(file_path)
            print(f"  - {f} ({size:,} bytes)")
        
        print(f"\n✅ Total Tables Extracted: {len(tables)}")
        print(f"✅ Key-Value Pairs Found: {len(key_value_pairs)}")
        print(f"✅ Sections Identified: {len(sections) if sections else 0}")
        print(f"✅ Overall Quality Score: {quality_report['overall_quality_score']:.1f}/100")
        
    except Exception as e:
        print(f"\n❌ ERROR during extraction: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
