# CPCL Web App - Supabase Setup Guide

## 1. Create Supabase Project

1. Go to [https://supabase.com](https://supabase.com)
2. Sign in or create an account
3. Click "New Project"
4. Enter project details:
   - **Name**: `cpcl-webapp`
   - **Database Password**: (save this securely)
   - **Region**: Southeast Asia (Singapore) for best performance

## 2. Get Project Credentials

After project is created:
1. Go to **Settings** > **API**
2. Copy these values:
   - **Project URL** (looks like `https://xxxx.supabase.co`)
   - **anon public** key (under Project API keys)

## 3. Update Environment Variables

Edit the `.env.local` file in `cpcl-webapp` folder:

```env
NEXT_PUBLIC_SUPABASE_URL=https://your-project-id.supabase.co
NEXT_PUBLIC_SUPABASE_ANON_KEY=your-anon-key-here
```

## 4. Run Database Schema

1. Go to **SQL Editor** in Supabase Dashboard
2. Copy and paste the contents of `D:\CPCL\processed_data\supabase_schema.sql`
3. Click **Run**

## 5. Import Data

Option A: Using SQL Editor
1. Go to **SQL Editor**
2. Run this SQL to import data:

```sql
-- Import will be done via API or CSV upload
```

Option B: Using Table Editor
1. Go to **Table Editor** > **cpcl_data**
2. Click **Insert** > **Import data from CSV**
3. Upload `D:\CPCL\processed_data\cpcl_webapp_data.csv`

## 6. Verify Setup

1. Go to **Table Editor** > **cpcl_data**
2. You should see 2,124 records
3. Try running a query in SQL Editor:

```sql
SELECT * FROM v_summary_kabupaten;
```

## 7. Deploy to Vercel

1. Push code to GitHub
2. Go to [https://vercel.com](https://vercel.com)
3. Import your repository
4. Add environment variables:
   - `NEXT_PUBLIC_SUPABASE_URL`
   - `NEXT_PUBLIC_SUPABASE_ANON_KEY`
5. Deploy!

## Files Generated

| File | Description |
|------|-------------|
| `facebook_custom_audience.csv` | Ready for Meta Ads Manager upload (2,059 records) |
| `cpcl_locations.geojson` | Map data with 585 valid coordinates |
| `cpcl_webapp_data.csv` | Complete dataset for Supabase import |
| `supabase_schema.sql` | Database schema with PostGIS support |

## Support

If you encounter issues:
1. Check browser console for errors
2. Verify environment variables are set correctly
3. Ensure Supabase project has PostGIS extension enabled
