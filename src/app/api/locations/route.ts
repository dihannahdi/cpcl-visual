import { NextResponse } from 'next/server';
import cpclData from '../../../../public/data/cpcl_locations.json';

export async function GET(request: Request) {
  const { searchParams } = new URL(request.url);
  const kabupaten = searchParams.get('kabupaten');
  const kecamatan = searchParams.get('kecamatan');
  const search = searchParams.get('search');

  let features = (cpclData as any).features;

  // Apply filters
  if (kabupaten) {
    features = features.filter((f: any) => f.properties.kabupaten === kabupaten);
  }
  if (kecamatan) {
    features = features.filter((f: any) => f.properties.kecamatan === kecamatan);
  }
  if (search) {
    const term = search.toLowerCase();
    features = features.filter((f: any) => 
      f.properties.kelompok_tani?.toLowerCase().includes(term) ||
      f.properties.ketua?.toLowerCase().includes(term) ||
      f.properties.desa?.toLowerCase().includes(term)
    );
  }

  return NextResponse.json({
    type: 'FeatureCollection',
    features,
    count: features.length,
  });
}
