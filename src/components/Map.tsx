'use client';

import { useEffect, useRef, useMemo } from 'react';
import { MapContainer, TileLayer, Marker, Popup, useMap, Circle } from 'react-leaflet';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';
import { CPCLLocation } from '@/types/cpcl';

// Fix for default marker icons in Leaflet with webpack
delete (L.Icon.Default.prototype as any)._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-icon-2x.png',
  iconUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-icon.png',
  shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-shadow.png',
});

interface MapProps {
  locations: CPCLLocation[];
  onSelectLocation: (location: CPCLLocation) => void;
  kabupatenColors: Record<string, string>;
}

// Component to fit bounds when locations change
function FitBounds({ locations }: { locations: CPCLLocation[] }) {
  const map = useMap();

  useEffect(() => {
    if (locations.length > 0) {
      const bounds = L.latLngBounds(
        locations.map((loc) => [loc.latitude, loc.longitude] as [number, number])
      );
      map.fitBounds(bounds, { padding: [50, 50], maxZoom: 12 });
    }
  }, [locations, map]);

  return null;
}

export default function Map({ locations, onSelectLocation, kabupatenColors }: MapProps) {
  // Default center (West Java)
  const defaultCenter: [number, number] = [-7.0, 107.6];
  const defaultZoom = 9;

  // Calculate bounds for initial view
  const bounds = useMemo(() => {
    if (locations.length === 0) return undefined;
    return L.latLngBounds(
      locations.map((loc) => [loc.latitude, loc.longitude] as [number, number])
    );
  }, [locations]);

  // Custom marker color based on kabupaten
  const getMarkerColor = (kabupaten: string): string => {
    return kabupatenColors[kabupaten] || '#888888';
  };

  // Convert hectares to circle radius in METERS (real-world scale)
  // Based on Leaflet Circle component which uses meters for radius
  // Formula: radius = sqrt(area / π) where area = hectares * 10,000 m²
  // This creates circles that accurately represent land area on the map
  const getCircleRadius = (luasHa: number): number => {
    if (!luasHa || luasHa <= 0) return 30; // Minimum 30m radius for visibility
    
    // 1 hectare = 10,000 m²
    // Area of circle = π * r²
    // Therefore: r = sqrt(area / π)
    const areaInSquareMeters = luasHa * 10000;
    const radius = Math.sqrt(areaInSquareMeters / Math.PI);
    
    // For reference:
    // 0.5 ha = ~40 meters radius
    // 1.0 ha = ~56 meters radius
    // 2.0 ha = ~80 meters radius
    // 5.0 ha = ~126 meters radius
    
    return radius;
  };

  // Calculate diameter in meters for display
  const getDiameterInMeters = (luasHa: number): number => {
    return Math.round(getCircleRadius(luasHa) * 2);
  };

  return (
    <MapContainer
      center={defaultCenter}
      zoom={defaultZoom}
      style={{ height: '600px', width: '100%' }}
      className="z-0"
    >
      <TileLayer
        attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
      />
      
      {/* Fit to bounds when locations change */}
      {locations.length > 0 && <FitBounds locations={locations} />}

      {/* Render circles with real-world meter-based radius */}
      {locations.map((location, index) => (
        <Circle
          key={location.id || index}
          center={[location.latitude, location.longitude]}
          radius={getCircleRadius(location.luas_lahan_ha)}
          pathOptions={{
            fillColor: getMarkerColor(location.kabupaten),
            fillOpacity: 0.6,
            color: '#ffffff',
            weight: 2,
          }}
          eventHandlers={{
            click: () => onSelectLocation(location),
          }}
        >
          <Popup>
            <div className="text-sm min-w-[200px]">
              <h3 className="font-bold text-green-700 mb-2 text-base">{location.kelompok_tani}</h3>
              <div className="space-y-1.5">
                <p className="text-gray-600">
                  <span className="font-semibold">Ketua:</span> {location.ketua}
                </p>
                <p className="text-gray-600">
                  <span className="font-semibold">Desa:</span> {location.desa}
                </p>
                <p className="text-gray-600">
                  <span className="font-semibold">Kecamatan:</span> {location.kecamatan}
                </p>
                <p className="text-gray-600">
                  <span className="font-semibold">Kabupaten:</span> {location.kabupaten}
                </p>
              </div>
              <div className="mt-3 pt-2 border-t border-gray-200 space-y-1.5">
                <div className="flex items-center gap-2 bg-green-50 p-2 rounded-lg">
                  <svg className="w-5 h-5 text-green-600 flex-shrink-0" fill="currentColor" viewBox="0 0 20 20">
                    <path fillRule="evenodd" d="M3 4a1 1 0 011-1h3a1 1 0 011 1v3a1 1 0 01-1 1H4a1 1 0 01-1-1V4zm2 2V5h1v1H5zM3 13a1 1 0 011-1h3a1 1 0 011 1v3a1 1 0 01-1 1H4a1 1 0 01-1-1v-3zm2 2v-1h1v1H5zM13 3a1 1 0 00-1 1v3a1 1 0 001 1h3a1 1 0 001-1V4a1 1 0 00-1-1h-3zm1 2v1h1V5h-1z" clipRule="evenodd"/>
                    <path d="M11 4a1 1 0 10-2 0v1a1 1 0 002 0V4zM10 7a1 1 0 011 1v1h2a1 1 0 110 2h-3a1 1 0 01-1-1V8a1 1 0 011-1zM16 9a1 1 0 100 2 1 1 0 000-2zM9 13a1 1 0 011-1h1a1 1 0 110 2v2a1 1 0 11-2 0v-3zM7 11a1 1 0 100-2H4a1 1 0 100 2h3zM17 13a1 1 0 01-1 1h-2a1 1 0 110-2h2a1 1 0 011 1zM16 17a1 1 0 100-2h-3a1 1 0 100 2h3z"/>
                  </svg>
                  <div className="flex-1">
                    <p className="text-xs text-gray-600 font-semibold">Luas Lahan</p>
                    <p className="text-lg font-bold text-green-700">{location.luas_lahan_ha} Ha</p>
                    <p className="text-xs text-gray-500 mt-0.5">≈ {getDiameterInMeters(location.luas_lahan_ha)}m diameter</p>
                  </div>
                </div>
                <div className="flex items-center gap-2 bg-blue-50 p-2 rounded-lg">
                  <svg className="w-5 h-5 text-blue-600 flex-shrink-0" fill="currentColor" viewBox="0 0 20 20">
                    <path fillRule="evenodd" d="M3.172 5.172a4 4 0 015.656 0L10 6.343l1.172-1.171a4 4 0 115.656 5.656L10 17.657l-6.828-6.829a4 4 0 010-5.656z" clipRule="evenodd"/>
                  </svg>
                  <div className="flex-1">
                    <p className="text-xs text-gray-600 font-semibold">Alokasi POC</p>
                    <p className="text-lg font-bold text-blue-700">{location.alokasi_poc_liter} Liter</p>
                  </div>
                </div>
              </div>
              {location.phone && (
                <div className="mt-2">
                  <a 
                    href={`tel:${location.phone}`} 
                    className="flex items-center gap-2 text-blue-600 hover:text-blue-800 hover:underline font-semibold"
                  >
                    <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
                      <path d="M2 3a1 1 0 011-1h2.153a1 1 0 01.986.836l.74 4.435a1 1 0 01-.54 1.06l-1.548.773a11.037 11.037 0 006.105 6.105l.774-1.548a1 1 0 011.059-.54l4.435.74a1 1 0 01.836.986V17a1 1 0 01-1 1h-2C7.82 18 2 12.18 2 5V3z"/>
                    </svg>
                    {location.phone}
                  </a>
                </div>
              )}
            </div>
          </Popup>
        </Circle>
      ))}

      {/* Scale Reference Legend */}
      <div className="leaflet-bottom leaflet-right" style={{ marginBottom: '30px', marginRight: '10px' }}>
        <div className="leaflet-control bg-white rounded-lg shadow-lg p-4 max-w-xs">
          <h4 className="text-sm font-bold text-gray-800 mb-3 flex items-center gap-2">
            <svg className="w-4 h-4 text-green-600" fill="currentColor" viewBox="0 0 20 20">
              <path fillRule="evenodd" d="M3 4a1 1 0 011-1h3a1 1 0 011 1v3a1 1 0 01-1 1H4a1 1 0 01-1-1V4zm2 2V5h1v1H5zM3 13a1 1 0 011-1h3a1 1 0 011 1v3a1 1 0 01-1 1H4a1 1 0 01-1-1v-3zm2 2v-1h1v1H5zM13 3a1 1 0 00-1 1v3a1 1 0 001 1h3a1 1 0 001-1V4a1 1 0 00-1-1h-3zm1 2v1h1V5h-1z" clipRule="evenodd"/>
              <path d="M11 4a1 1 0 10-2 0v1a1 1 0 002 0V4zM10 7a1 1 0 011 1v1h2a1 1 0 110 2h-3a1 1 0 01-1-1V8a1 1 0 011-1zM16 9a1 1 0 100 2 1 1 0 000-2zM9 13a1 1 0 011-1h1a1 1 0 110 2v2a1 1 0 11-2 0v-3zM7 11a1 1 0 100-2H4a1 1 0 100 2h3zM17 13a1 1 0 01-1 1h-2a1 1 0 110-2h2a1 1 0 011 1zM16 17a1 1 0 100-2h-3a1 1 0 100 2h3z"/>
            </svg>
            Real-World Scale
          </h4>
          <p className="text-xs text-gray-600 mb-3">Circle sizes represent actual land area</p>
          <div className="space-y-2">
            <div className="flex items-center justify-between text-xs">
              <span className="text-gray-700 font-medium">0.5 Ha</span>
              <span className="text-gray-500">≈ 80m diameter</span>
            </div>
            <div className="flex items-center justify-between text-xs">
              <span className="text-gray-700 font-medium">1.0 Ha</span>
              <span className="text-gray-500">≈ 113m diameter</span>
            </div>
            <div className="flex items-center justify-between text-xs">
              <span className="text-gray-700 font-medium">2.0 Ha</span>
              <span className="text-gray-500">≈ 160m diameter</span>
            </div>
            <div className="flex items-center justify-between text-xs">
              <span className="text-gray-700 font-medium">5.0 Ha</span>
              <span className="text-gray-500">≈ 252m diameter</span>
            </div>
          </div>
          <div className="mt-3 pt-3 border-t border-gray-200">
            <p className="text-xs text-gray-500 italic">
              💡 Zoom in/out to see accurate land proportions
            </p>
          </div>
        </div>
      </div>
    </MapContainer>
  );
}
