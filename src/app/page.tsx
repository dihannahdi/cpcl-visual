'use client';

import { useEffect, useState, useMemo } from 'react';
import dynamic from 'next/dynamic';
import { CPCLLocation, KabupatenSummary, FilterState, MapStats } from '@/types/cpcl';

// Dynamic import for Leaflet components (client-side only)
const MapComponent = dynamic(() => import('@/components/Map'), {
  ssr: false,
  loading: () => (
    <div className="w-full h-[600px] bg-gradient-to-br from-green-50 to-blue-50 flex items-center justify-center">
      <div className="text-center">
        <div className="relative mb-6">
          <div className="animate-spin rounded-full h-16 w-16 border-4 border-gray-200 mx-auto"></div>
          <div className="animate-spin rounded-full h-16 w-16 border-t-4 border-green-600 mx-auto absolute top-0 left-1/2 -translate-x-1/2"></div>
        </div>
        <p className="text-gray-700 font-semibold text-lg">Memuat peta...</p>
        <p className="text-gray-500 text-sm mt-2">Mohon tunggu sebentar</p>
      </div>
    </div>
  ),
});

// Import GeoJSON data statically
import cpclData from '../../public/data/cpcl_locations.json';

export default function Home() {
  const [locations, setLocations] = useState<CPCLLocation[]>([]);
  const [kabupatenSummary, setKabupatenSummary] = useState<KabupatenSummary[]>([]);
  const [filters, setFilters] = useState<FilterState>({
    kabupaten: '',
    kecamatan: '',
    searchTerm: '',
  });
  const [selectedLocation, setSelectedLocation] = useState<CPCLLocation | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  // Load data on mount
  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      // Transform GeoJSON features to CPCLLocation format
      const geoData = cpclData as any;
      const transformedLocations: CPCLLocation[] = geoData.features.map((feature: any, index: number) => ({
        id: feature.properties.id || `loc-${index}`,
        no: feature.properties.no || index + 1,
        kabupaten: feature.properties.kabupaten,
        kecamatan: feature.properties.kecamatan,
        desa: feature.properties.desa,
        kelompok_tani: feature.properties.kelompok_tani,
        ketua: feature.properties.ketua,
        phone: feature.properties.phone,
        latitude: feature.geometry.coordinates[1],
        longitude: feature.geometry.coordinates[0],
        coord_quality: feature.properties.coord_quality || 'valid',
        komoditi: feature.properties.komoditi || 'Padi',
        luas_lahan_ha: feature.properties.luas_lahan_ha || 0,
        alokasi_poc_liter: feature.properties.alokasi_poc_liter || 0,
        customer_value: feature.properties.customer_value || 0,
      }));

      setLocations(transformedLocations);

      // Calculate kabupaten summary
      const summaryMap = new Map<string, KabupatenSummary>();
      transformedLocations.forEach((loc) => {
        const existing = summaryMap.get(loc.kabupaten);
        if (existing) {
          existing.total_kelompok++;
          existing.total_luas_ha += loc.luas_lahan_ha;
          existing.total_poc_liter += loc.alokasi_poc_liter;
          existing.with_coordinates++;
          if (loc.phone) existing.with_phone++;
        } else {
          summaryMap.set(loc.kabupaten, {
            kabupaten: loc.kabupaten,
            total_kelompok: 1,
            total_luas_ha: loc.luas_lahan_ha,
            total_poc_liter: loc.alokasi_poc_liter,
            with_coordinates: 1,
            with_phone: loc.phone ? 1 : 0,
          });
        }
      });
      setKabupatenSummary(Array.from(summaryMap.values()).sort((a, b) => b.total_kelompok - a.total_kelompok));
    } catch (error) {
      console.error('Error loading data:', error);
    } finally {
      setIsLoading(false);
    }
  };

  // Filtered locations
  const filteredLocations = useMemo(() => {
    return locations.filter((loc) => {
      if (filters.kabupaten && loc.kabupaten !== filters.kabupaten) return false;
      if (filters.kecamatan && loc.kecamatan !== filters.kecamatan) return false;
      if (filters.searchTerm) {
        const term = filters.searchTerm.toLowerCase();
        return (
          loc.kelompok_tani.toLowerCase().includes(term) ||
          loc.ketua?.toLowerCase().includes(term) ||
          loc.desa.toLowerCase().includes(term)
        );
      }
      return true;
    });
  }, [locations, filters]);

  // Available kecamatan based on selected kabupaten
  const availableKecamatan = useMemo(() => {
    if (!filters.kabupaten) return [];
    const kecamatanSet = new Set(
      locations.filter((loc) => loc.kabupaten === filters.kabupaten).map((loc) => loc.kecamatan)
    );
    return Array.from(kecamatanSet).sort();
  }, [locations, filters.kabupaten]);

  // Statistics
  const stats: MapStats = useMemo(() => {
    const locs = filteredLocations;
    return {
      totalLocations: locs.length,
      totalKabupaten: new Set(locs.map((l) => l.kabupaten)).size,
      totalKecamatan: new Set(locs.map((l) => l.kecamatan)).size,
      totalLuasHa: locs.reduce((sum, l) => sum + (l.luas_lahan_ha || 0), 0),
      totalPocLiter: locs.reduce((sum, l) => sum + (l.alokasi_poc_liter || 0), 0),
    };
  }, [filteredLocations]);

  // Color mapping for kabupaten
  const kabupatenColors: Record<string, string> = {
    'Kabupaten Tasikmalaya': '#e63946',
    'Kabupaten Ciamis': '#f4a261',
    'Kab. Sumedang': '#2a9d8f',
    'Kabupaten Bandung Barat': '#264653',
    'Kabupaten Bandung': '#e9c46a',
    'Kabupaten Garut': '#9b59b6',
    'Kota Tasikmalaya': '#3498db',
    'Kota Bandung': '#1abc9c',
  };

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-green-50 via-blue-50 to-purple-50 flex items-center justify-center">
        <div className="text-center">
          <div className="relative">
            <div className="animate-spin rounded-full h-20 w-20 border-4 border-gray-200 mx-auto"></div>
            <div className="animate-spin rounded-full h-20 w-20 border-t-4 border-green-600 mx-auto absolute top-0 left-1/2 -translate-x-1/2"></div>
          </div>
          <p className="text-xl font-semibold text-gray-700 mt-6">Memuat data CPCL...</p>
          <p className="text-sm text-gray-500 mt-2">Mohon tunggu sebentar</p>
        </div>
      </div>
    );
  }

  return (
    <main className="min-h-screen bg-gradient-to-br from-green-50 via-blue-50 to-purple-50">
      {/* Header */}
      <header className="bg-gradient-to-r from-green-600 via-green-700 to-emerald-800 text-white py-8 shadow-2xl relative overflow-hidden">
        <div className="absolute inset-0 bg-black opacity-5"></div>
        <div className="absolute inset-0 bg-gradient-to-r from-transparent via-white to-transparent opacity-10 transform -skew-x-12"></div>
        <div className="container mx-auto px-4 relative z-10">
          <div className="flex items-center gap-3 mb-2">
            <div className="bg-white bg-opacity-20 backdrop-blur-sm rounded-xl p-3">
              <svg className="w-8 h-8" fill="currentColor" viewBox="0 0 20 20">
                <path fillRule="evenodd" d="M5.05 4.05a7 7 0 119.9 9.9L10 18.9l-4.95-4.95a7 7 0 010-9.9zM10 11a2 2 0 100-4 2 2 0 000 4z" clipRule="evenodd"/>
              </svg>
            </div>
            <h1 className="text-4xl font-bold tracking-tight">Peta CPCL - CBI</h1>
          </div>
          <p className="text-green-100 text-lg ml-14">
            Visualisasi Cakupan Wilayah Calon Petani Calon Lokasi - Jawa Barat
          </p>
        </div>
      </header>

      <div className="container mx-auto px-4 py-8">
        {/* Stats Cards */}
        <div className="grid grid-cols-2 md:grid-cols-5 gap-6 mb-8">
          <div className="group bg-white rounded-2xl shadow-lg hover:shadow-2xl transition-all duration-300 p-6 border-t-4 border-green-500 transform hover:-translate-y-1">
            <div className="flex items-center justify-between mb-2">
              <div className="bg-green-100 rounded-full p-3">
                <svg className="w-6 h-6 text-green-600" fill="currentColor" viewBox="0 0 20 20">
                  <path d="M13 6a3 3 0 11-6 0 3 3 0 016 0zM18 8a2 2 0 11-4 0 2 2 0 014 0zM14 15a4 4 0 00-8 0v3h8v-3zM6 8a2 2 0 11-4 0 2 2 0 014 0zM16 18v-3a5.972 5.972 0 00-.75-2.906A3.005 3.005 0 0119 15v3h-3zM4.75 12.094A5.973 5.973 0 004 15v3H1v-3a3 3 0 013.75-2.906z"/>
                </svg>
              </div>
            </div>
            <div className="text-4xl font-extrabold text-green-600 mb-1">{stats.totalLocations.toLocaleString()}</div>
            <div className="text-gray-600 text-sm font-medium">Kelompok Tani</div>
          </div>
          
          <div className="group bg-white rounded-2xl shadow-lg hover:shadow-2xl transition-all duration-300 p-6 border-t-4 border-blue-500 transform hover:-translate-y-1">
            <div className="flex items-center justify-between mb-2">
              <div className="bg-blue-100 rounded-full p-3">
                <svg className="w-6 h-6 text-blue-600" fill="currentColor" viewBox="0 0 20 20">
                  <path fillRule="evenodd" d="M4 4a2 2 0 012-2h8a2 2 0 012 2v12a1 1 0 110 2h-3a1 1 0 01-1-1v-2a1 1 0 00-1-1H9a1 1 0 00-1 1v2a1 1 0 01-1 1H4a1 1 0 110-2V4zm3 1h2v2H7V5zm2 4H7v2h2V9zm2-4h2v2h-2V5zm2 4h-2v2h2V9z" clipRule="evenodd"/>
                </svg>
              </div>
            </div>
            <div className="text-4xl font-extrabold text-blue-600 mb-1">{stats.totalKabupaten}</div>
            <div className="text-gray-600 text-sm font-medium">Kabupaten/Kota</div>
          </div>
          
          <div className="group bg-white rounded-2xl shadow-lg hover:shadow-2xl transition-all duration-300 p-6 border-t-4 border-purple-500 transform hover:-translate-y-1">
            <div className="flex items-center justify-between mb-2">
              <div className="bg-purple-100 rounded-full p-3">
                <svg className="w-6 h-6 text-purple-600" fill="currentColor" viewBox="0 0 20 20">
                  <path fillRule="evenodd" d="M5.05 4.05a7 7 0 119.9 9.9L10 18.9l-4.95-4.95a7 7 0 010-9.9zM10 11a2 2 0 100-4 2 2 0 000 4z" clipRule="evenodd"/>
                </svg>
              </div>
            </div>
            <div className="text-4xl font-extrabold text-purple-600 mb-1">{stats.totalKecamatan}</div>
            <div className="text-gray-600 text-sm font-medium">Kecamatan</div>
          </div>
          
          <div className="group bg-white rounded-2xl shadow-lg hover:shadow-2xl transition-all duration-300 p-6 border-t-4 border-amber-500 transform hover:-translate-y-1">
            <div className="flex items-center justify-between mb-2">
              <div className="bg-amber-100 rounded-full p-3">
                <svg className="w-6 h-6 text-amber-600" fill="currentColor" viewBox="0 0 20 20">
                  <path fillRule="evenodd" d="M3 4a1 1 0 011-1h3a1 1 0 011 1v3a1 1 0 01-1 1H4a1 1 0 01-1-1V4zm2 2V5h1v1H5zM3 13a1 1 0 011-1h3a1 1 0 011 1v3a1 1 0 01-1 1H4a1 1 0 01-1-1v-3zm2 2v-1h1v1H5zM13 3a1 1 0 00-1 1v3a1 1 0 001 1h3a1 1 0 001-1V4a1 1 0 00-1-1h-3zm1 2v1h1V5h-1z" clipRule="evenodd"/>
                  <path d="M11 4a1 1 0 10-2 0v1a1 1 0 002 0V4zM10 7a1 1 0 011 1v1h2a1 1 0 110 2h-3a1 1 0 01-1-1V8a1 1 0 011-1zM16 9a1 1 0 100 2 1 1 0 000-2zM9 13a1 1 0 011-1h1a1 1 0 110 2v2a1 1 0 11-2 0v-3zM7 11a1 1 0 100-2H4a1 1 0 100 2h3zM17 13a1 1 0 01-1 1h-2a1 1 0 110-2h2a1 1 0 011 1zM16 17a1 1 0 100-2h-3a1 1 0 100 2h3z"/>
                </svg>
              </div>
            </div>
            <div className="text-4xl font-extrabold text-amber-600 mb-1">{stats.totalLuasHa.toLocaleString()}</div>
            <div className="text-gray-600 text-sm font-medium">Luas Lahan (Ha)</div>
          </div>
          
          <div className="group bg-white rounded-2xl shadow-lg hover:shadow-2xl transition-all duration-300 p-6 border-t-4 border-rose-500 transform hover:-translate-y-1">
            <div className="flex items-center justify-between mb-2">
              <div className="bg-rose-100 rounded-full p-3">
                <svg className="w-6 h-6 text-rose-600" fill="currentColor" viewBox="0 0 20 20">
                  <path fillRule="evenodd" d="M3.172 5.172a4 4 0 015.656 0L10 6.343l1.172-1.171a4 4 0 115.656 5.656L10 17.657l-6.828-6.829a4 4 0 010-5.656z" clipRule="evenodd"/>
                </svg>
              </div>
            </div>
            <div className="text-4xl font-extrabold text-rose-600 mb-1">{stats.totalPocLiter.toLocaleString()}</div>
            <div className="text-gray-600 text-sm font-medium">Alokasi POC (Liter)</div>
          </div>
        </div>

        {/* Filters */}
        <div className="bg-white rounded-2xl shadow-xl p-6 mb-8 border border-gray-100">
          <div className="flex items-center gap-2 mb-4">
            <div className="bg-gradient-to-r from-green-600 to-emerald-600 rounded-lg p-2">
              <svg className="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 4a1 1 0 011-1h16a1 1 0 011 1v2.586a1 1 0 01-.293.707l-6.414 6.414a1 1 0 00-.293.707V17l-4 4v-6.586a1 1 0 00-.293-.707L3.293 7.293A1 1 0 013 6.586V4z"/>
              </svg>
            </div>
            <h3 className="text-lg font-bold text-gray-800">Filter Data</h3>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div>
              <label className="block text-sm font-semibold text-gray-700 mb-2">Kabupaten/Kota</label>
              <div className="relative">
                <select
                  className="w-full px-4 py-3 border-2 border-gray-200 rounded-xl focus:ring-2 focus:ring-green-500 focus:border-green-500 transition-all appearance-none bg-white font-medium text-gray-700 hover:border-gray-300"
                  value={filters.kabupaten}
                  onChange={(e) => setFilters({ ...filters, kabupaten: e.target.value, kecamatan: '' })}
                >
                  <option value="">Semua Kabupaten</option>
                  {kabupatenSummary.map((k) => (
                    <option key={k.kabupaten} value={k.kabupaten}>
                      {k.kabupaten} ({k.total_kelompok})
                    </option>
                  ))}
                </select>
                <div className="absolute inset-y-0 right-0 flex items-center pr-3 pointer-events-none">
                  <svg className="w-5 h-5 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7"/>
                  </svg>
                </div>
              </div>
            </div>
            <div>
              <label className="block text-sm font-semibold text-gray-700 mb-2">Kecamatan</label>
              <div className="relative">
                <select
                  className="w-full px-4 py-3 border-2 border-gray-200 rounded-xl focus:ring-2 focus:ring-green-500 focus:border-green-500 transition-all appearance-none bg-white font-medium text-gray-700 hover:border-gray-300 disabled:bg-gray-100 disabled:cursor-not-allowed"
                  value={filters.kecamatan}
                  onChange={(e) => setFilters({ ...filters, kecamatan: e.target.value })}
                  disabled={!filters.kabupaten}
                >
                  <option value="">Semua Kecamatan</option>
                  {availableKecamatan.map((k) => (
                    <option key={k} value={k}>
                      {k}
                    </option>
                  ))}
                </select>
                <div className="absolute inset-y-0 right-0 flex items-center pr-3 pointer-events-none">
                  <svg className="w-5 h-5 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7"/>
                  </svg>
                </div>
              </div>
            </div>
            <div>
              <label className="block text-sm font-semibold text-gray-700 mb-2">Pencarian</label>
              <div className="relative">
                <div className="absolute inset-y-0 left-0 flex items-center pl-4 pointer-events-none">
                  <svg className="w-5 h-5 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"/>
                  </svg>
                </div>
                <input
                  type="text"
                  placeholder="Cari kelompok tani, ketua, desa..."
                  className="w-full pl-11 pr-4 py-3 border-2 border-gray-200 rounded-xl focus:ring-2 focus:ring-green-500 focus:border-green-500 transition-all font-medium text-gray-700 hover:border-gray-300"
                  value={filters.searchTerm}
                  onChange={(e) => setFilters({ ...filters, searchTerm: e.target.value })}
                />
              </div>
            </div>
          </div>
          {(filters.kabupaten || filters.kecamatan || filters.searchTerm) && (
            <button
              className="mt-4 px-6 py-2.5 text-sm font-semibold bg-gradient-to-r from-gray-100 to-gray-200 hover:from-gray-200 hover:to-gray-300 rounded-xl text-gray-700 transition-all shadow-sm hover:shadow-md transform hover:-translate-y-0.5"
              onClick={() => setFilters({ kabupaten: '', kecamatan: '', searchTerm: '' })}
            >
              ✕ Reset Filter
            </button>
          )}
        </div>

        {/* Map and Legend */}
        <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
          {/* Map */}
          <div className="lg:col-span-3 bg-white rounded-2xl shadow-2xl overflow-hidden border border-gray-100">
            <MapComponent
              locations={filteredLocations}
              onSelectLocation={setSelectedLocation}
              kabupatenColors={kabupatenColors}
            />
          </div>

          {/* Legend and Selected Location */}
          <div className="space-y-6">
            {/* Legend */}
            <div className="bg-white rounded-2xl shadow-xl p-5 border border-gray-100">
              <div className="flex items-center gap-2 mb-4">
                <div className="bg-gradient-to-r from-purple-600 to-indigo-600 rounded-lg p-2">
                  <svg className="w-5 h-5 text-white" fill="currentColor" viewBox="0 0 20 20">
                    <path fillRule="evenodd" d="M5.05 4.05a7 7 0 119.9 9.9L10 18.9l-4.95-4.95a7 7 0 010-9.9zM10 11a2 2 0 100-4 2 2 0 000 4z" clipRule="evenodd"/>
                  </svg>
                </div>
                <h3 className="text-base font-bold text-gray-800">Legenda Kabupaten</h3>
              </div>
              <div className="space-y-1.5">
                {kabupatenSummary.map((k) => (
                  <div
                    key={k.kabupaten}
                    className={`flex items-center justify-between text-sm cursor-pointer hover:bg-gradient-to-r hover:from-green-50 hover:to-emerald-50 p-2.5 rounded-xl transition-all ${
                      filters.kabupaten === k.kabupaten ? 'bg-gradient-to-r from-green-100 to-emerald-100 shadow-sm' : ''
                    }`}
                    onClick={() =>
                      setFilters({
                        ...filters,
                        kabupaten: filters.kabupaten === k.kabupaten ? '' : k.kabupaten,
                        kecamatan: '',
                      })
                    }
                  >
                    <div className="flex items-center gap-2.5">
                      <div
                        className="w-4 h-4 rounded-full shadow-md ring-2 ring-white"
                        style={{ backgroundColor: kabupatenColors[k.kabupaten] || '#888' }}
                      />
                      <span className="text-gray-700 font-medium truncate max-w-[120px]">{k.kabupaten.replace('Kabupaten ', 'Kab. ')}</span>
                    </div>
                    <span className="font-bold text-gray-600 bg-gray-100 px-2.5 py-1 rounded-lg text-xs">{k.total_kelompok}</span>
                  </div>
                ))}
              </div>
            </div>

            {/* Circle Size Guide */}
            <div className="bg-white rounded-2xl shadow-xl p-5 border border-gray-100">
              <div className="flex items-center gap-2 mb-4">
                <div className="bg-gradient-to-r from-amber-600 to-orange-600 rounded-lg p-2">
                  <svg className="w-5 h-5 text-white" fill="currentColor" viewBox="0 0 20 20">
                    <path fillRule="evenodd" d="M3 4a1 1 0 011-1h3a1 1 0 011 1v3a1 1 0 01-1 1H4a1 1 0 01-1-1V4zm2 2V5h1v1H5zM3 13a1 1 0 011-1h3a1 1 0 011 1v3a1 1 0 01-1 1H4a1 1 0 01-1-1v-3zm2 2v-1h1v1H5zM13 3a1 1 0 00-1 1v3a1 1 0 001 1h3a1 1 0 001-1V4a1 1 0 00-1-1h-3zm1 2v1h1V5h-1z" clipRule="evenodd"/>
                    <path d="M11 4a1 1 0 10-2 0v1a1 1 0 002 0V4zM10 7a1 1 0 011 1v1h2a1 1 0 110 2h-3a1 1 0 01-1-1V8a1 1 0 011-1zM16 9a1 1 0 100 2 1 1 0 000-2zM9 13a1 1 0 011-1h1a1 1 0 110 2v2a1 1 0 11-2 0v-3zM7 11a1 1 0 100-2H4a1 1 0 100 2h3zM17 13a1 1 0 01-1 1h-2a1 1 0 110-2h2a1 1 0 011 1zM16 17a1 1 0 100-2h-3a1 1 0 100 2h3z"/>
                  </svg>
                </div>
                <h3 className="text-base font-bold text-gray-800">Ukuran Titik</h3>
              </div>
              <p className="text-xs text-gray-600 mb-3">Ukuran lingkaran proporsional dengan luas lahan</p>
              <div className="space-y-3">
                <div className="flex items-center gap-3">
                  <div className="flex items-center justify-center w-12">
                    <div className="w-3 h-3 rounded-full bg-green-500 shadow-sm"></div>
                  </div>
                  <span className="text-sm text-gray-700">≤ 5 Ha</span>
                </div>
                <div className="flex items-center gap-3">
                  <div className="flex items-center justify-center w-12">
                    <div className="w-5 h-5 rounded-full bg-green-500 shadow-sm"></div>
                  </div>
                  <span className="text-sm text-gray-700">≈ 10 Ha</span>
                </div>
                <div className="flex items-center gap-3">
                  <div className="flex items-center justify-center w-12">
                    <div className="w-6 h-6 rounded-full bg-green-500 shadow-sm"></div>
                  </div>
                  <span className="text-sm text-gray-700">≈ 15 Ha</span>
                </div>
                <div className="flex items-center gap-3">
                  <div className="flex items-center justify-center w-12">
                    <div className="w-7 h-7 rounded-full bg-green-500 shadow-sm"></div>
                  </div>
                  <span className="text-sm text-gray-700">≈ 20 Ha</span>
                </div>
                <div className="flex items-center gap-3">
                  <div className="flex items-center justify-center w-12">
                    <div className="w-8 h-8 rounded-full bg-green-500 shadow-sm"></div>
                  </div>
                  <span className="text-sm text-gray-700">≥ 25 Ha</span>
                </div>
              </div>
            </div>

            {/* Selected Location Info */}
            {selectedLocation && (
              <div className="bg-gradient-to-br from-green-50 to-emerald-50 rounded-2xl shadow-xl p-5 border-2 border-green-200">
                <div className="flex items-center gap-2 mb-3">
                  <div className="bg-gradient-to-r from-green-600 to-emerald-600 rounded-lg p-2">
                    <svg className="w-5 h-5 text-white" fill="currentColor" viewBox="0 0 20 20">
                      <path fillRule="evenodd" d="M5.05 4.05a7 7 0 119.9 9.9L10 18.9l-4.95-4.95a7 7 0 010-9.9zM10 11a2 2 0 100-4 2 2 0 000 4z" clipRule="evenodd"/>
                    </svg>
                  </div>
                  <h3 className="text-base font-bold text-gray-800">Detail Lokasi</h3>
                </div>
                <div className="space-y-2.5 text-sm">
                  <div className="bg-white bg-opacity-70 rounded-lg p-2.5">
                    <span className="text-gray-600 font-semibold block mb-1">Kelompok Tani</span>
                    <span className="font-bold text-gray-900">{selectedLocation.kelompok_tani}</span>
                  </div>
                  <div className="bg-white bg-opacity-70 rounded-lg p-2.5">
                    <span className="text-gray-600 font-semibold">Ketua: </span>
                    <span className="text-gray-900 font-medium">{selectedLocation.ketua}</span>
                  </div>
                  <div className="bg-white bg-opacity-70 rounded-lg p-2.5">
                    <span className="text-gray-600 font-semibold">Desa: </span>
                    <span className="text-gray-900 font-medium">{selectedLocation.desa}</span>
                  </div>
                  <div className="bg-white bg-opacity-70 rounded-lg p-2.5">
                    <span className="text-gray-600 font-semibold">Kecamatan: </span>
                    <span className="text-gray-900 font-medium">{selectedLocation.kecamatan}</span>
                  </div>
                  <div className="bg-white bg-opacity-70 rounded-lg p-2.5">
                    <span className="text-gray-600 font-semibold">Kabupaten: </span>
                    <span className="text-gray-900 font-medium">{selectedLocation.kabupaten}</span>
                  </div>
                  <div className="border-t-2 border-green-200 my-2"></div>
                  <div className="bg-white bg-opacity-70 rounded-lg p-2.5">
                    <span className="text-gray-600 font-semibold">Luas Lahan: </span>
                    <span className="font-bold text-green-700">{selectedLocation.luas_lahan_ha} Ha</span>
                  </div>
                  <div className="bg-white bg-opacity-70 rounded-lg p-2.5">
                    <span className="text-gray-600 font-semibold">Alokasi POC: </span>
                    <span className="font-bold text-blue-700">{selectedLocation.alokasi_poc_liter} Liter</span>
                  </div>
                  {selectedLocation.phone && (
                    <div className="bg-white bg-opacity-70 rounded-lg p-2.5">
                      <span className="text-gray-600 font-semibold">Telepon: </span>
                      <a href={`tel:${selectedLocation.phone}`} className="text-blue-600 hover:text-blue-800 font-semibold hover:underline">
                        {selectedLocation.phone}
                      </a>
                    </div>
                  )}
                  <div className="text-xs text-gray-500 bg-white bg-opacity-50 rounded-lg p-2 mt-2">
                    <span className="font-semibold">Koordinat:</span> {selectedLocation.latitude.toFixed(6)}, {selectedLocation.longitude.toFixed(6)}
                  </div>
                </div>
              </div>
            )}
          </div>
        </div>

        {/* Data Table */}
        <div className="mt-8 bg-white rounded-2xl shadow-xl overflow-hidden border border-gray-100">
          <div className="bg-gradient-to-r from-gray-50 to-gray-100 p-5 border-b border-gray-200">
            <div className="flex items-center gap-3">
              <div className="bg-gradient-to-r from-blue-600 to-indigo-600 rounded-lg p-2">
                <svg className="w-5 h-5 text-white" fill="currentColor" viewBox="0 0 20 20">
                  <path fillRule="evenodd" d="M3 4a1 1 0 011-1h12a1 1 0 110 2H4a1 1 0 01-1-1zm0 4a1 1 0 011-1h12a1 1 0 110 2H4a1 1 0 01-1-1zm0 4a1 1 0 011-1h12a1 1 0 110 2H4a1 1 0 01-1-1zm0 4a1 1 0 011-1h12a1 1 0 110 2H4a1 1 0 01-1-1z" clipRule="evenodd"/>
                </svg>
              </div>
              <h3 className="text-lg font-bold text-gray-800">Data Kelompok Tani</h3>
              <span className="ml-auto bg-green-100 text-green-800 font-bold px-4 py-1.5 rounded-full text-sm">
                {filteredLocations.length} data
              </span>
            </div>
          </div>
          <div className="overflow-x-auto max-h-[500px]">
            <table className="min-w-full divide-y divide-gray-200">
              <thead className="bg-gradient-to-r from-gray-100 to-gray-50 sticky top-0 z-10">
                <tr>
                  <th className="px-6 py-4 text-left text-xs font-bold text-gray-700 uppercase tracking-wider">
                    Kelompok Tani
                  </th>
                  <th className="px-6 py-4 text-left text-xs font-bold text-gray-700 uppercase tracking-wider">
                    Ketua
                  </th>
                  <th className="px-6 py-4 text-left text-xs font-bold text-gray-700 uppercase tracking-wider">
                    Lokasi
                  </th>
                  <th className="px-6 py-4 text-left text-xs font-bold text-gray-700 uppercase tracking-wider">
                    Luas (Ha)
                  </th>
                  <th className="px-6 py-4 text-left text-xs font-bold text-gray-700 uppercase tracking-wider">
                    POC (L)
                  </th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-100">
                {filteredLocations.slice(0, 100).map((loc) => (
                  <tr
                    key={loc.id}
                    className="hover:bg-gradient-to-r hover:from-green-50 hover:to-emerald-50 cursor-pointer transition-all"
                    onClick={() => setSelectedLocation(loc)}
                  >
                    <td className="px-6 py-4 text-sm font-semibold text-gray-900">{loc.kelompok_tani}</td>
                    <td className="px-6 py-4 text-sm text-gray-700">{loc.ketua}</td>
                    <td className="px-6 py-4 text-sm text-gray-700">
                      <div className="font-medium">{loc.desa}</div>
                      <div className="text-xs text-gray-500">{loc.kecamatan}</div>
                    </td>
                    <td className="px-6 py-4 text-sm font-semibold text-green-700">{loc.luas_lahan_ha}</td>
                    <td className="px-6 py-4 text-sm font-semibold text-blue-700">{loc.alokasi_poc_liter}</td>
                  </tr>
                ))}
              </tbody>
            </table>
            {filteredLocations.length > 100 && (
              <div className="p-6 text-center text-sm bg-gradient-to-r from-gray-50 to-gray-100 border-t border-gray-200">
                <div className="flex items-center justify-center gap-2 text-gray-600">
                  <svg className="w-5 h-5 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"/>
                  </svg>
                  <span className="font-medium">Menampilkan <span className="font-bold text-green-600">100</span> dari <span className="font-bold text-green-600">{filteredLocations.length}</span> data</span>
                </div>
                <p className="text-xs text-gray-500 mt-1">Gunakan filter untuk mempersempit hasil</p>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Footer */}
      <footer className="bg-gradient-to-r from-gray-900 via-gray-800 to-gray-900 text-gray-300 py-8 mt-12 relative overflow-hidden">
        <div className="absolute inset-0 bg-gradient-to-r from-green-900 via-transparent to-green-900 opacity-10"></div>
        <div className="container mx-auto px-4 text-center relative z-10">
          <div className="flex items-center justify-center gap-2 mb-3">
            <svg className="w-8 h-8 text-green-400" fill="currentColor" viewBox="0 0 20 20">
              <path fillRule="evenodd" d="M5.05 4.05a7 7 0 119.9 9.9L10 18.9l-4.95-4.95a7 7 0 010-9.9zM10 11a2 2 0 100-4 2 2 0 000 4z" clipRule="evenodd"/>
            </svg>
            <p className="text-lg font-bold text-white">CPCL Coverage Map</p>
          </div>
          <p className="text-sm text-gray-400 mb-4">Calon Petani Calon Lokasi Jawa Barat</p>
          <div className="flex flex-wrap items-center justify-center gap-6 text-xs text-gray-400">
            <div className="flex items-center gap-2">
              <span className="font-semibold text-green-400">2,124</span>
              <span>Kelompok Tani</span>
            </div>
            <div className="w-1 h-1 bg-gray-600 rounded-full"></div>
            <div className="flex items-center gap-2">
              <span className="font-semibold text-green-400">8</span>
              <span>Kabupaten/Kota</span>
            </div>
            <div className="w-1 h-1 bg-gray-600 rounded-full"></div>
            <div className="flex items-center gap-2">
              <span className="font-semibold text-green-400">131</span>
              <span>Kecamatan</span>
            </div>
          </div>
        </div>
      </footer>
    </main>
  );
}
