// CPCL Data Types

export interface CPCLLocation {
  id: string;
  no: number;
  kabupaten: string;
  kecamatan: string;
  desa: string;
  kelompok_tani: string;
  ketua: string;
  nik?: string;
  simluhtan?: string;
  phone?: string;
  latitude: number;
  longitude: number;
  coord_quality: string;
  komoditi: string;
  luas_lahan_ha: number;
  alokasi_poc_liter: number;
  customer_value: number;
}

export interface KabupatenSummary {
  kabupaten: string;
  total_kelompok: number;
  total_luas_ha: number;
  total_poc_liter: number;
  with_coordinates: number;
  with_phone: number;
}

export interface MapStats {
  totalLocations: number;
  totalKabupaten: number;
  totalKecamatan: number;
  totalLuasHa: number;
  totalPocLiter: number;
}

export interface FilterState {
  kabupaten: string;
  kecamatan: string;
  searchTerm: string;
}

export interface GeoJSONFeature {
  type: 'Feature';
  properties: {
    id: string;
    kelompok_tani: string;
    ketua: string;
    kabupaten: string;
    kecamatan: string;
    desa: string;
    luas_lahan_ha: number;
    alokasi_poc_liter: number;
    phone?: string;
    komoditi: string;
  };
  geometry: {
    type: 'Point';
    coordinates: [number, number];
  };
}

export interface GeoJSONCollection {
  type: 'FeatureCollection';
  features: GeoJSONFeature[];
}
