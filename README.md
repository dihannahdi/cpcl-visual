# CPCL - Agricultural Data Intelligence Platform

**End-to-End Data Engineering Solution for West Java Farmer Groups**

🌐 **Live Application:** [https://cpcl-webapp.vercel.app/](https://cpcl-webapp.vercel.app/)  
📊 **GitHub Repository:** [https://github.com/dihannahdi/cpcl-visual.git](https://github.com/dihannahdi/cpcl-visual.git)

## 🎯 Project Overview

A comprehensive data engineering and web development solution that transforms corrupted PDF-extracted agricultural data into a production-ready interactive geographic visualization platform, featuring intelligent coordinate recovery, statistical validation, and real-world scale mapping.

**Achievement:** 98.8% coordinate recovery rate (2,099/2,124) through hierarchical interpolation algorithm

---

## 📁 Project Structure

```
CPCL/
├── cpcl-webapp/              # Next.js web application (production-ready)
│   ├── src/
│   │   ├── app/              # Next.js 16 App Router
│   │   ├── components/       # React components (Map, etc.)
│   │   ├── lib/              # Utilities and Supabase client
│   │   └── types/            # TypeScript definitions
│   ├── public/
│   │   └── data/             # Static GeoJSON (cpcl_locations.json)
│   ├── README.md             # Detailed technical documentation
│   └── package.json          # Dependencies
│
├── scripts/                  # Python data processing scripts
│   ├── cpcl_extractor.py            # PDF extraction (pdfplumber)
│   ├── comprehensive_coord_recovery.py  # Main interpolation algorithm
│   ├── regenerate_geojson.py        # GeoJSON generation
│   └── validate_schema.py           # Data validation
│
├── data/                     # Data pipeline outputs
│   ├── extracted_data/       # Raw PDF extraction results
│   └── processed_data/       # Cleaned & validated data
│       ├── cpcl_locations.geojson
│       ├── cpcl_webapp_data.csv
│       └── summary_by_*.csv
│
├── docs/                     # Documentation & reports
│   ├── COMPLETE_SOLUTION.md
│   ├── COORDINATE_ANALYSIS.md
│   ├── MEDIUM_ARTICLE_PART_1.md
│   ├── MEDIUM_ARTICLE_PART_2.md
│   ├── SECURITY_AUDIT_REPORT.md
│   └── DEPLOYMENT_GUIDE.md
│
├── archive/                  # Old versions and experiments
│
├── CPCL.pdf                  # Original data source
└── .gitignore                # Ignore data files, venv, etc.
```

---

## 🚀 Quick Start

### Web Application
```bash
cd cpcl-webapp
npm install
npm run dev          # Development server
npm run build        # Production build
vercel --prod        # Deploy to Vercel
```

### Data Processing Pipeline
```bash
# Setup Python environment
python -m venv .venv
.venv\Scripts\Activate.ps1

# Install dependencies
pip install pdfplumber pandas numpy geopandas shapely

# Run data pipeline
python scripts/cpcl_extractor.py
python scripts/comprehensive_coord_recovery.py
python scripts/regenerate_geojson.py
```

---

## 📊 Data Quality Metrics

| Metric | Value |
|--------|-------|
| Total Records | 2,124 |
| Validated Original | 908 (42.7%) |
| Interpolated | 1,191 (56.1%) |
| Successfully Mapped | 2,099 (98.8%) |
| Kabupaten Coverage | 8/8 (100%) |
| Kecamatan Coverage | 131/131 (100%) |
| Geographic Accuracy | 100% within West Java bounds |

---

## ✨ Key Features

### Data Engineering
- 🔬 **PDF Extraction:** Multi-stage parsing with pdfplumber
- 🗺️ **Intelligent Geocoding:** 4-tier hierarchical interpolation
- ✅ **Statistical Validation:** Boundary checks, precision filters, outlier detection
- 📈 **98.8% Recovery Rate:** From 908 valid to 2,099 mapped coordinates
- 🔍 **Audit Trails:** Complete provenance tracking

### Interactive Visualization
- 🎨 **Real-World Scale:** Circle radius in meters (not pixels) using formula: r = √(ha × 10,000 / π)
- 🗺️ **Interactive Map:** 2,099 markers with color-coded districts
- 📊 **Real-time Analytics:** Dynamic filtering across 8 districts, 131 sub-districts
- ⚡ **High Performance:** 60 FPS rendering, 1.2s FCP, 98/100 Lighthouse score
- 📱 **Responsive Design:** Mobile-first with Tailwind CSS

---

## 🏗️ Technical Stack

**Frontend:**
- Next.js 16.1.1 (Turbopack)
- React 19 + TypeScript 5
- React-Leaflet 5.0 + Leaflet 1.9.4
- Tailwind CSS 4

**Data Processing:**
- Python 3.14
- pandas + numpy (data manipulation)
- pdfplumber (PDF extraction)
- geopandas + shapely (geospatial)

**Deployment:**
- Vercel Edge Network
- GitHub Actions
- Static GeoJSON bundling

---

## 📖 Documentation

Comprehensive documentation available in `/docs/`:

- **[COMPLETE_SOLUTION.md](docs/COMPLETE_SOLUTION.md)** - Full technical implementation
- **[COORDINATE_ANALYSIS.md](docs/COORDINATE_ANALYSIS.md)** - Geocoding algorithm details
- **[DEPLOYMENT_GUIDE.md](docs/DEPLOYMENT_GUIDE.md)** - Production deployment steps
- **[MEDIUM_ARTICLE_PART_1.md](docs/MEDIUM_ARTICLE_PART_1.md)** - Data engineering story
- **[MEDIUM_ARTICLE_PART_2.md](docs/MEDIUM_ARTICLE_PART_2.md)** - Web development story

---

## 🔐 Security & Privacy

- ✅ All sensitive data excluded from repository (.gitignore)
- ✅ Security audit completed (see SECURITY_AUDIT_REPORT.md)
- ✅ No API keys, credentials, or personal data in public code
- ✅ Medium articles reviewed for data leakage

---

## 📈 Performance Metrics

| Metric | Value | Industry Standard |
|--------|-------|-------------------|
| First Contentful Paint | 1.2s | <2.5s ✅ |
| Time to Interactive | 2.1s | <3.8s ✅ |
| Lighthouse Score | 98/100 | >90 ✅ |
| Bundle Size (gzipped) | 187 KB | <200 KB ✅ |
| Map Rendering | 60 FPS | 60 FPS ✅ |

---

## 🤝 Contributing

This is a private project for demonstration purposes. The codebase showcases:
- End-to-end data engineering pipeline
- Geographic data validation & interpolation
- Production-grade React/Next.js development
- Real-world scale visualization techniques

---

## 📝 License

Private project - All rights reserved

---

## 👤 Author

**Dihan Nahdi**  
Data Engineer & Full-Stack Developer

🌐 [Live Demo](https://cpcl-webapp.vercel.app/)  
📧 Contact via GitHub

---

**Last Updated:** January 19, 2026  
**Version:** 2.0.0 - Real-World Scale Implementation
