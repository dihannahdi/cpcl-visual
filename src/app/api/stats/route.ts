import { NextResponse } from 'next/server';
import cpclData from '../../../../public/data/cpcl_locations.json';

interface KabupatenSummary {
  kabupaten: string;
  total_kelompok: number;
  total_luas_ha: number;
  total_poc_liter: number;
  with_coordinates: number;
}

export async function GET() {
  const features = (cpclData as any).features;
  
  // Calculate summary by kabupaten
  const summaryMap = new Map<string, KabupatenSummary>();
  
  features.forEach((f: any) => {
    const kab = f.properties.kabupaten;
    const existing = summaryMap.get(kab);
    
    if (existing) {
      existing.total_kelompok++;
      existing.total_luas_ha += f.properties.luas_lahan_ha || 0;
      existing.total_poc_liter += f.properties.alokasi_poc_liter || 0;
      existing.with_coordinates++;
    } else {
      summaryMap.set(kab, {
        kabupaten: kab,
        total_kelompok: 1,
        total_luas_ha: f.properties.luas_lahan_ha || 0,
        total_poc_liter: f.properties.alokasi_poc_liter || 0,
        with_coordinates: 1,
      });
    }
  });

  const summaries = Array.from(summaryMap.values())
    .sort((a, b) => b.total_kelompok - a.total_kelompok);

  // Overall statistics
  const stats = {
    totalLocations: features.length,
    totalKabupaten: summaries.length,
    totalKecamatan: new Set(features.map((f: any) => f.properties.kecamatan)).size,
    totalLuasHa: summaries.reduce((sum, s) => sum + s.total_luas_ha, 0),
    totalPocLiter: summaries.reduce((sum, s) => sum + s.total_poc_liter, 0),
  };

  return NextResponse.json({
    stats,
    byKabupaten: summaries,
  });
}
