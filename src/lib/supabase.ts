import { createClient } from '@supabase/supabase-js';

const supabaseUrl = process.env.NEXT_PUBLIC_SUPABASE_URL!;
const supabaseAnonKey = process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY!;

export const supabase = createClient(supabaseUrl, supabaseAnonKey);

// Types for CPCL data
export interface CPCLLocation {
  id: number;
  no: number;
  kabupaten: string;
  kecamatan: string;
  desa: string;
  kelompok_tani: string;
  ketua: string;
  nik?: string;
  simluhtan?: string;
  phone?: string;
  latitude?: number;
  longitude?: number;
  coord_quality?: string;
  komoditi: string;
  luas_lahan_ha?: number;
  alokasi_poc_liter?: number;
  customer_value?: number;
}

export interface KabupatenSummary {
  kabupaten: string;
  total_kelompok: number;
  total_luas_ha: number;
  total_poc_liter: number;
  with_coordinates: number;
  with_phone: number;
  avg_customer_value: number;
}

export interface KecamatanSummary {
  kabupaten: string;
  kecamatan: string;
  total_kelompok: number;
  total_luas_ha: number;
  total_poc_liter: number;
  with_coordinates: number;
}
