// react-app/src/components/MapTracker.tsx
import React, { useEffect, useState } from 'react';
// useMap hook'unu import ediyoruz
import { MapContainer, TileLayer, Marker, Popup, useMap } from 'react-leaflet';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';
import { io, Socket } from 'socket.io-client';

// Leaflet ikonlarını düzeltmek için
delete (L.Icon.Default.prototype as any)._getIconUrl;
L.Icon.Default.mergeOptions({
    iconRetinaUrl: 'https://unpkg.com/leaflet@1.7.1/dist/images/marker-icon-2x.png',
    iconUrl: 'https://unpkg.com/leaflet@1.7.1/dist/images/marker-icon.png',
    shadowUrl: 'https://unpkg.com/leaflet@1.7.1/dist/images/marker-shadow.png',
});

// Konum verisi için interface tanımlayalım
interface PositionData {
    lat: number;
    lon: number;
}

// Harita konumunu güncelleyecek yardımcı bileşen
// Bu bileşen MapContainer'ın içinde olmalı ki useMap'e erişebilsin
const MapUpdater: React.FC<{ position: PositionData }> = ({ position }) => {
    const map = useMap(); // MapContainer'dan harita örneğini al
    
    useEffect(() => {
        // Harita örneğinin tipini L.Map olarak doğruluyoruz
        // setView ve getZoom metotları L.Map tipinde mevcut
        if (map instanceof L.Map) { // Type guard ile kontrol
            map.setView([position.lat, position.lon], map.getZoom());
        }
    }, [position, map]); // position veya map değiştiğinde tetikle

    return null; // Görsel bir şey render etmez
};


const MapTracker = () => {
    // Haritanın başlangıç konumu
    const [position, setPosition] = useState<PositionData>({ lat: 40.988229, lon: 29.033621 });
    
    // mapInstance state'ine artık gerek yok, çünkü harita örneğine MapUpdater içinden erişiyoruz.
    // const [mapInstance, setMapInstance] = useState<L.Map | null>(null);

    useEffect(() => {
        const socket: Socket = io('http://localhost:5000'); // Flask uygulamasının çalıştığı adres

        socket.on('connect', () => {
            console.log('[React-WS] Connected to Flask WebSocket server.');
        });

        socket.on('disconnect', () => {
            console.log('[React-WS] Disconnected from Flask WebSocket server.');
        });

        socket.on('position_update', (data: PositionData) => {
            const { lat, lon } = data;
            setPosition({ lat, lon });
            // console.log(`[React-WS] Received position: Lat ${lat.toFixed(6)}, Lon ${lon.toFixed(6)}`);
        });

        socket.on('connect_error', (error: Error) => {
            console.error('[React-WS] Socket.IO connection error:', error);
        });

        // Bileşen unmount edildiğinde bağlantıyı kapat
        return () => {
            socket.disconnect();
        };
    }, []); // Bağımlılık dizisi boş kalır, çünkü mapInstance veya mapUpdater içindeki map artık burada doğrudan kullanılmıyor.

    return (
        <MapContainer
            center={[position.lat, position.lon]}
            zoom={15}
            scrollWheelZoom={true}
            style={{ height: '80vh', width: '100%' }}
            // whenCreated prop'unu kaldırdık
        >
            <TileLayer
                attribution='&copy; <a href="http://osm.org/copyright">OpenStreetMap</a> contributors'
                url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
            />
            <Marker position={[position.lat, position.lon]}>
                <Popup>
                    Robot Konumu <br /> Lat: {position.lat.toFixed(6)}, Lon: {position.lon.toFixed(6)}
                </Popup>
            </Marker>
            
            {/* Harita konumunu güncelleyen bileşeni buraya ekliyoruz */}
            <MapUpdater position={position} />
        </MapContainer>
    );
};

export default MapTracker;