# Quick Deployment Commands

## Prerequisites
```powershell
# Install Vercel CLI (if not already installed)
npm install -g vercel

# Login to Vercel
vercel login
```

## Step 1: Fix Vercel Team Permissions

The deployment is blocked due to team permissions. Choose one of these solutions:

### Option A: Link to Personal Account (Recommended)
```powershell
cd D:\CPCL\cpcl-webapp

# Remove existing Vercel link
Remove-Item -Path .vercel -Recurse -Force -ErrorAction SilentlyContinue

# Re-link to your personal account
vercel link --yes

# Deploy to production
vercel --prod
```

### Option B: Request Team Access
1. Go to: https://vercel.com/dihannahdi/settings/general
2. Ensure your email `dihannahdi@gmail.com` has proper access rights
3. Contact team admin to grant deployment permissions

## Step 2: Deploy to Vercel Production

```powershell
cd D:\CPCL\cpcl-webapp

# Build locally first (verify no errors)
npm run build

# Deploy to production
vercel --prod

# Expected output:
# ✓ Production: https://cpcl-webapp-xxx.vercel.app [copied to clipboard]
```

## Step 3: Deploy Supabase Schema

### Via Supabase SQL Editor (Manual - Required)

1. **Open SQL Editor:**
   ```
   https://supabase.com/dashboard/project/sfyyrgwzvnjlxlcgcwig/sql/new
   ```

2. **Copy SQL Schema:**
   - File location: `D:\CPCL\processed_data\supabase_schema_updated.sql`
   - Or run in PowerShell:
   ```powershell
   Get-Content D:\CPCL\processed_data\supabase_schema_updated.sql | Set-Clipboard
   ```

3. **Execute in Supabase:**
   - Paste the SQL
   - Click "Run" button
   - Wait for "Success" message

4. **Verify Schema:**
   ```sql
   SELECT tablename FROM pg_tables WHERE schemaname = 'public';
   -- Should show: cpcl_data
   
   SELECT * FROM pg_extension WHERE extname = 'postgis';
   -- Should show: PostGIS extension enabled
   ```

## Step 4: Import Data to Supabase

### Via Supabase Dashboard (Recommended)

1. **Open Table Editor:**
   ```
   https://supabase.com/dashboard/project/sfyyrgwzvnjlxlcgcwig/editor
   ```

2. **Import CSV:**
   - Click on `cpcl_data` table
   - Click "Insert" → "Import data from CSV"
   - Select file: `D:\CPCL\processed_data\cpcl_webapp_data_cleaned.csv`
   - **Important:** Use the CLEANED version (fixes numeric overflow error)
   - Map columns (auto-detected)
   - Click "Import"

3. **Wait for import:**
   - 2,124 records should be imported
   - Takes approximately 1-2 minutes

4. **Verify Data:**
   ```sql
   SELECT COUNT(*) FROM cpcl_data;
   -- Expected: 2124
   
   SELECT coord_quality, COUNT(*) 
   FROM cpcl_data 
   GROUP BY coord_quality;
   -- Expected:
   -- complete: 1738 (improved from 1559!)
   -- partial: 202
   -- null: 184
   ```

## Step 5: Configure Vercel Environment Variables

If not already set, add these in Vercel Dashboard:

1. Go to: https://vercel.com/dashboard → Your Project → Settings → Environment Variables

2. Add variables:
   ```
   NEXT_PUBLIC_SUPABASE_URL=https://sfyyrgwzvnjlxlcgcwig.supabase.co
   NEXT_PUBLIC_SUPABASE_ANON_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InNmeXlyZ3d6dm5qbHhsY2djd2lnIiwicm9sZSI6ImFub24iLCJpYXQiOjE3Njc2NzgxMjAsImV4cCI6MjA4MzI1NDEyMH0.zTDQg40YdxscxUyuvZWelqR60b2QBAwlMLNJSMVKfUI
   ```

3. Click "Save"

4. Redeploy if needed:
   ```powershell
   vercel --prod --force
   ```

## Step 6: Verify Deployment

### Check Web App
1. Open production URL (from vercel output)
2. Verify map loads
3. Check that 1,559 points are visible
4. Test filtering by region
5. Test search functionality

### Check Database
```sql
-- Test spatial query
SELECT kelompok_tani, desa, kabupaten 
FROM cpcl_data 
WHERE location IS NOT NULL 
LIMIT 10;

-- Test nearby groups function
SELECT * FROM get_nearby_groups(-7.35, 108.52, 5);

-- Check coverage density
SELECT * FROM get_coverage_density();
```

## Troubleshooting

### Issue: "Git author must have access to team"
**Solution:**
```powershell
cd D:\CPCL\cpcl-webapp
Remove-Item .vercel -Recurse -Force
vercel link --yes
# Select your personal account (not team)
vercel --prod
```

### Issue: Build fails on Vercel
**Solution:**
```powershell
# Test build locally first
npm run build

# Check for errors in terminal
# Fix any TypeScript or ESLint errors
# Then deploy again
vercel --prod
```

### Issue: Map not showing data
**Solution:**
1. Check browser console for errors
2. Verify Supabase data imported:
   ```sql
   SELECT COUNT(*) FROM cpcl_data WHERE latitude IS NOT NULL;
   ```
3. Check environment variables in Vercel
4. Verify API routes working: `/api/locations` and `/api/stats`

### Issue: SQL import fails
**Solution:**
1. Ensure PostGIS extension is enabled first
2. Import in smaller batches (500-1000 records at a time)
3. Or use SQL INSERT statements instead of CSV import

## One-Command Deployment (After Permissions Fixed)

```powershell
# Complete deployment in one go
cd D:\CPCL\cpcl-webapp && npm run build && vercel --prod
```

## Expected Timeline

- ✅ Build: ~1 minute
- ✅ Vercel Deploy: ~2 minutes
- ✅ Supabase Schema: ~1 minute (manual)
- ✅ Data Import: ~2 minutes
- ✅ Verification: ~2 minutes

**Total: ~8 minutes** (assuming no errors)

## Success Indicators

✅ Vercel deployment shows green checkmark
✅ Production URL opens and loads
✅ Map shows 1,559 coordinate points
✅ Database contains 2,124 records
✅ Filters and search working
✅ Mobile responsive
✅ No console errors

---

**Current Status:**
- ✅ Build: Successful (no errors)
- ⏳ Vercel Deploy: Blocked by team permissions (fix with Option A above)
- ⏳ Supabase Schema: Ready (manual deployment required)
- ⏳ Data Import: Ready (CSV file prepared)

**Next Action:** Run Option A commands to fix Vercel permissions, then deploy!
