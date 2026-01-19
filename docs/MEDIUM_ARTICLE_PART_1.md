# From PDF Chaos to Interactive Maps: A Data Engineering Journey (Part 1)

## The Challenge: Turning 2,000+ PDF Rows into Actionable Geographic Data

### The Starting Point

What began as a seemingly straightforward task—extracting data from a PDF document—quickly evolved into a fascinating journey through data extraction, geocoding, validation, and web visualization. The mission: transform over 2,000 farmer group records scattered across PDF tables into an interactive, production-ready web application with accurate geographic mapping.

The catch? The PDF had corrupted coordinates, missing data, and complex table structures that would test every data engineering principle in the book.

### Act 1: The PDF Extraction Nightmare

#### The Initial Approach

Like many data projects, it started optimistically. "Just extract the tables from the PDF," they said. "It'll be straightforward," they said.

The reality? Far more complex.

**Tools in the Arsenal:**
- **PyPDF2** - For basic PDF parsing
- **pdfplumber** - For table detection and extraction
- **tabula-py** - For structured table extraction
- **pandas** - For data manipulation and cleaning

#### The First Extraction Attempt

```python
import pdfplumber
import pandas as pd

def extract_tables_from_pdf(pdf_path):
    with pdfplumber.open(pdf_path) as pdf:
        all_data = []
        for page in pdf.pages:
            tables = page.extract_tables()
            for table in tables:
                all_data.extend(table)
        return pd.DataFrame(all_data)
```

**Result:** Partially successful. We got data, but...

**Problems Discovered:**
1. **Merged cells** creating inconsistent row counts
2. **Multi-line text** splitting single records across rows
3. **Coordinate formatting** with mixed precision (some -7.0, some -7.123456)
4. **Phone numbers** with inconsistent formatting (62xxx vs 0xxx)
5. **Header rows** appearing randomly mid-document

### Act 2: The Coordinate Crisis

#### The Discovery

After successfully extracting the data, we loaded 2,124 farmer groups into our system. Victory! Or so we thought...

When visualizing the data on a map, something was **terribly wrong**: points scattered across Indonesia—from Sumatra to Sulawesi to Papua. This was supposed to be West Java only!

**The Investigation:**

```python
# Deep dive into coordinate patterns
df['lat_rounded'] = df['latitude'].apply(lambda x: x == round(x))
df['lon_rounded'] = df['longitude'].apply(lambda x: x == round(x))

suspicious = df[df['lat_rounded'] | df['lon_rounded']]
print(f"Suspicious coordinates: {len(suspicious)}")
```

**Findings:**
- **577 records** had exact values: -7.0, 108.0 (placeholder coordinates!)
- **370 records** had positive latitude (northern hemisphere—wrong!)
- **43 records** pointed to Sulawesi/Papua (longitude > 115°)
- **3 records** pointed to Sumatra (longitude < 100°)

#### Root Cause Analysis

The PDF extraction had corrupted the coordinate data during the process. Some theories:
1. **OCR errors** - misread decimal points
2. **Cell merging** - coordinates from wrong rows
3. **Precision loss** - rounding during extraction
4. **Copy-paste artifacts** - manual data entry errors

**The Solution Strategy:**
Rather than manually fixing 1,000+ coordinates, we needed an intelligent recovery system.

### Act 3: Geographic Intelligence - The Coordinate Recovery Algorithm

#### The Multi-Tier Recovery Approach

We developed a hierarchical coordinate interpolation system with **strict validation**:

```python
# West Java boundaries (strict validation)
JABAR_BOUNDS = {
    'lat_min': -8.5,
    'lat_max': -5.5,
    'lon_min': 105.0,
    'lon_max': 109.0
}

def is_valid_coordinate(lat, lon):
    """Strict validation: must be within bounds AND have decimals"""
    if not (JABAR_BOUNDS['lat_min'] <= lat <= JABAR_BOUNDS['lat_max']):
        return False
    if not (JABAR_BOUNDS['lon_min'] <= lon <= JABAR_BOUNDS['lon_max']):
        return False
    # Reject whole numbers (placeholders)
    if lat == round(lat) or lon == round(lon):
        return False
    return True
```

#### The Recovery Hierarchy

**Tier 1: Validate Existing Coordinates**
- Only accept coordinates within West Java bounds
- Require decimal precision (reject rounded values)
- Result: **908 valid coordinates** (42.7%)

**Tier 2: Village-Level Centroid Interpolation**
```python
# Build centroids from VALID coordinates only
desa_centroids = df[df['coord_quality'] == 'valid'].groupby('desa').agg({
    'latitude': 'mean',
    'longitude': 'mean',
    'kelompok_tani': 'count'
}).rename(columns={'kelompok_tani': 'valid_count'})

# Only use centroids with 2+ valid points
reliable_centroids = desa_centroids[desa_centroids['valid_count'] >= 2]
```
- Result: **181 records recovered** from village centroids

**Tier 3: Sub-district Level (Kecamatan)**
- For villages with insufficient data
- Result: **303 records recovered**

**Tier 4: District Level (Kabupaten)**
- Last resort for completely missing areas
- Result: **707 records recovered**

**Final Statistics:**
- ✅ **2,099 / 2,124** successfully geocoded (**98.8% success rate**)
- ✅ **100% within West Java** bounds (verified)
- ✅ **Coordinate range:** lat -7.8116 to -6.4233, lon 107.0492 to 108.6304

### Key Lessons Learned (Part 1)

#### 1. **Never Trust PDF Coordinates Blindly**
PDF extraction is lossy. Always validate with geographic boundaries and statistical analysis.

#### 2. **Hierarchical Interpolation Works**
When data is corrupted, use geographic hierarchy (village → sub-district → district) for intelligent recovery.

#### 3. **Strict Validation is Critical**
Our initial "100%" recovery included bad data. Adding strict validation (rejecting whole numbers) saved the project.

#### 4. **Statistical Anomaly Detection**
```python
# Find outliers
df['z_score_lat'] = (df['latitude'] - df['latitude'].mean()) / df['latitude'].std()
outliers = df[abs(df['z_score_lat']) > 3]
```
This caught coordinates pointing to the wrong islands.

#### 5. **Keep Audit Trails**
We added metadata columns:
```python
df['coord_quality'] = 'valid' | 'interpolated_desa' | 'interpolated_kecamatan'
df['coord_source'] = 'original' | 'desa_centroid' | 'kecamatan_centroid'
```

This allowed us to track confidence levels and debug issues.

### Coming Up in Part 2

In the next article, we'll dive into:
- 🗺️ **Building the Interactive Map** with React + Leaflet
- 📊 **Proportional Symbol Mapping** (circle sizes representing land area)
- 🎨 **Professional UI/UX Design** with Tailwind CSS
- 🚀 **Production Deployment** with Next.js and Vercel
- 🔧 **Advanced Optimizations** and performance tricks

The journey from messy data to beautiful visualization is just beginning!

---

## Technical Stack Summary

**Data Processing:**
- Python 3.x with pandas, numpy
- pdfplumber for PDF extraction
- Custom validation algorithms

**Data Quality:**
- Multi-tier interpolation strategy
- Geographic boundary validation
- Statistical outlier detection
- Audit trail maintenance

**Output Format:**
- Clean CSV with quality indicators
- GeoJSON for web mapping
- 2,099 validated geographic points

**Key Metrics:**
- 98.8% coordinate recovery rate
- 100% geographic accuracy (West Java bounds)
- 908 original valid + 1,191 interpolated

---

*In Part 2, we'll transform this clean data into a production-ready web application with stunning visualizations and professional-grade UI. Stay tuned!*

---

**About This Series:**
This is a real-world case study in data engineering, geocoding, and web development. All techniques described are production-tested and include actual code patterns used in the project. Project-specific details have been generalized to focus on transferable skills and methodologies.
