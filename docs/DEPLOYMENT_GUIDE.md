# CPCL Deployment Guide

## Step-by-Step Deployment Instructions

### Step 1: Deploy SQL Schema to Supabase ✅

**Supabase Project Details:**
- URL: `https://sfyyrgwzvnjlxlcgcwig.supabase.co`
- Project Reference: `sfyyrgwzvnjlxlcgcwig`

**Manual Deployment (Required):**

1. **Open Supabase SQL Editor:**
   - Go to: https://supabase.com/dashboard/project/sfyyrgwzvnjlxlcgcwig/sql/new
   - Login with your Supabase account

2. **Copy and Paste SQL Schema:**
   - Open file: `D:\CPCL\processed_data\supabase_schema_updated.sql`
   - Copy entire content
   - Paste into Supabase SQL Editor
   - Click "Run" button

3. **Verify Schema Creation:**
   ```sql
   -- Check if table was created
   SELECT COUNT(*) FROM cpcl_data;
   -- Expected result: 0 (empty table, ready for import)
   
   -- Check extensions
   SELECT * FROM pg_extension WHERE extname = 'postgis';
   -- Should show PostGIS extension enabled
   ```

### Step 2: Import Data to Supabase

**Option A: Via Supabase Dashboard (Recommended)**

1. Go to Table Editor: https://supabase.com/dashboard/project/sfyyrgwzvnjlxlcgcwig/editor
2. Select `cpcl_data` table
3. Click "Insert" → "Import data from CSV"
4. Upload: `D:\CPCL\processed_data\cpcl_webapp_data.csv`
5. Map columns to match table schema
6. Click "Import"

**Option B: Via SQL Insert (for smaller batches)**
- The CSV has 2,124 records
- Import in batches of 500 records to avoid timeouts

### Step 3: Deploy Web App to Vercel 🚀

The web app is already configured for deployment!

**Deploy to Production:**

```powershell
cd D:\CPCL\cpcl-webapp

# Install Vercel CLI if not already installed
npm install -g vercel

# Deploy to production
vercel --prod
```

**What happens during deployment:**
1. Vercel will detect Next.js project
2. Build the application (`npm run build`)
3. Deploy to production
4. Provide a production URL (e.g., `https://cpcl-webapp-xxx.vercel.app`)

**Environment Variables:**
✅ Already configured in `.env.local`:
- `NEXT_PUBLIC_SUPABASE_URL`
- `NEXT_PUBLIC_SUPABASE_ANON_KEY`

**Note:** You may need to add these same variables in Vercel dashboard:
- Go to: https://vercel.com/dashboard
- Select your project
- Settings → Environment Variables
- Add the same variables from `.env.local`

### Step 4: Verify Deployment ✅

**Check Database:**
```sql
-- Verify record count
SELECT COUNT(*) FROM cpcl_data;
-- Expected: 2124

-- Check coordinate distribution
SELECT coord_quality, COUNT(*) 
FROM cpcl_data 
GROUP BY coord_quality 
ORDER BY COUNT(*) DESC;
-- Expected:
-- 'complete': 1559
-- 'partial': 208
-- 'out_of_bounds': 240
-- null: 117

-- Test spatial query
SELECT * FROM get_nearby_groups(-7.35, 108.52, 5);
-- Should return groups within 5km radius
```

**Check Web App:**
1. Open production URL from Vercel
2. Verify map loads with 1,559 points
3. Test filtering by kabupaten/kecamatan
4. Test search functionality
5. Verify coordinate quality indicators

### Step 5: Post-Deployment Tasks

**A. Enable Supabase Realtime (Optional)**
```sql
-- Enable realtime for cpcl_data table
ALTER PUBLICATION supabase_realtime ADD TABLE cpcl_data;
```

**B. Set Up Monitoring**
- Supabase: Check "Logs" tab for errors
- Vercel: Check "Analytics" and "Speed Insights"

**C. Configure Backups**
- Supabase: Enable daily backups in Settings → Database
- Consider export schedule for CSV backups

## Quick Deployment Commands

```powershell
# Build and test locally first
cd D:\CPCL\cpcl-webapp
npm run build
npm run start

# If local test successful, deploy to Vercel
vercel --prod

# Check deployment status
vercel ls
```

## Troubleshooting

### Issue: Supabase schema error during import
**Solution:** Ensure PostGIS extension is enabled first:
```sql
CREATE EXTENSION IF NOT EXISTS postgis;
```

### Issue: Vercel build fails
**Solution:** 
1. Check build logs in Vercel dashboard
2. Verify all dependencies in `package.json`
3. Run `npm run build` locally to test

### Issue: Map not showing points
**Solution:**
1. Check browser console for API errors
2. Verify Supabase credentials in environment variables
3. Check if data was imported correctly:
   ```sql
   SELECT COUNT(*) FROM cpcl_data WHERE latitude IS NOT NULL AND longitude IS NOT NULL;
   ```

## Production URLs

- **Supabase Dashboard:** https://supabase.com/dashboard/project/sfyyrgwzvnjlxlcgcwig
- **Vercel Dashboard:** https://vercel.com/dashboard
- **Production Web App:** (Will be provided after `vercel --prod` deployment)

## Data Files Ready for Import

All files are in: `D:\CPCL\processed_data\`

1. ✅ `supabase_schema_updated.sql` - Database schema (FIXED precision)
2. ✅ `cpcl_webapp_data_cleaned.csv` - Main data (2,124 records, 1,738 valid coords)
3. ✅ `cpcl_locations_cleaned.geojson` - GeoJSON for mapping (1,738 points)
4. ✅ `summary_by_kabupaten.csv` - Aggregated stats
5. ✅ `summary_by_kecamatan.csv` - Aggregated stats

## Success Metrics

After deployment, verify:
- ✅ Database has 2,124 records
- ✅ 1,738 points visible on map (improved from 1,559!)
- ✅ PostGIS queries working
- ✅ Web app loading in <3 seconds
- ✅ Map interactions smooth
- ✅ Filters working correctly

## Next Steps After Deployment

1. **Test user flows** - Search, filter, view details
2. **Performance testing** - Check load times with full dataset
3. **Mobile testing** - Verify responsive design
4. **SEO optimization** - Add meta tags, sitemap
5. **Analytics** - Set up Google Analytics or Vercel Analytics
6. **Custom domain** - Configure custom domain in Vercel (optional)

---

**Status:** 🚀 Ready for Production Deployment
**Estimated Time:** 15-20 minutes for complete deployment
