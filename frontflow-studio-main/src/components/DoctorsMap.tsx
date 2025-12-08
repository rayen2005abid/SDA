import React, { useState, useEffect, Component, ErrorInfo } from 'react';
import { MapContainer, TileLayer, Marker, Popup, useMap } from 'react-leaflet';
import 'leaflet/dist/leaflet.css';
import L from 'leaflet';
import { Doctor } from '@/lib/api';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { MapPin, Star, Navigation, User } from 'lucide-react';
import { Card } from '@/components/ui/card';

// Fix for default Leaflet icons in React
import icon from 'leaflet/dist/images/marker-icon.png';
import iconShadow from 'leaflet/dist/images/marker-shadow.png';

// Fix global icon issue only once
const DefaultIcon = L.icon({
    iconUrl: icon,
    shadowUrl: iconShadow,
    iconSize: [25, 41],
    iconAnchor: [12, 41]
});
L.Marker.prototype.options.icon = DefaultIcon;

// Custom icon for user location
const userIcon = new L.Icon({
    iconUrl: 'https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-2x-blue.png',
    shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/0.7.7/images/marker-shadow.png',
    iconSize: [25, 41],
    iconAnchor: [12, 41],
    popupAnchor: [1, -34],
    shadowSize: [41, 41]
});

// Custom icon for doctors
const doctorIcon = new L.Icon({
    iconUrl: 'https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-2x-red.png',
    shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/0.7.7/images/marker-shadow.png',
    iconSize: [25, 41],
    iconAnchor: [12, 41],
    popupAnchor: [1, -34],
    shadowSize: [41, 41]
});

// Error Boundary Component
class ErrorBoundary extends Component<{ children: React.ReactNode }, { hasError: boolean, error: Error | null }> {
    constructor(props: { children: React.ReactNode }) {
        super(props);
        this.state = { hasError: false, error: null };
    }

    static getDerivedStateFromError(error: Error) {
        return { hasError: true, error };
    }

    componentDidCatch(error: Error, errorInfo: ErrorInfo) {
        console.error("Map Error:", error, errorInfo);
    }

    render() {
        if (this.state.hasError) {
            return (
                <Card className="h-[600px] flex items-center justify-center bg-destructive/10 p-6">
                    <div className="text-center">
                        <h3 className="text-lg font-bold text-destructive mb-2">Map Failed to Render</h3>
                        <p className="text-sm text-muted-foreground mb-4">Something went wrong while loading the map.</p>
                        <code className="block bg-black/10 p-2 rounded text-xs text-left overflow-auto max-w-lg mx-auto">
                            {this.state.error?.message}
                        </code>
                        <Button
                            variant="outline"
                            className="mt-4"
                            onClick={() => this.setState({ hasError: false })}
                        >
                            Try Again
                        </Button>
                    </div>
                </Card>
            );
        }
        return this.props.children;
    }
}

interface DoctorsMapProps {
    doctors: Doctor[];
}

// Component to recenter map when user location changes
function RecenterMap({ lat, lng }: { lat: number; lng: number }) {
    const map = useMap();
    useEffect(() => {
        map.setView([lat, lng], 13);
    }, [lat, lng, map]);
    return null;
}

function DoctorsMapContent({ doctors }: DoctorsMapProps) {
    const [userLocation, setUserLocation] = useState<{ lat: number, lng: number } | null>(null);

    useEffect(() => {
        if (navigator.geolocation) {
            navigator.geolocation.getCurrentPosition(
                (position) => {
                    setUserLocation({
                        lat: position.coords.latitude,
                        lng: position.coords.longitude
                    });
                },
                (error) => {
                    console.error("Error getting location:", error);
                }
            );
        }
    }, []);

    // Default center (New York) if user location not found
    const center = userLocation || { lat: 40.7128, lng: -74.0060 };

    return (
        <div className="h-[600px] w-full rounded-lg overflow-hidden border shadow-sm relative z-0">
            <MapContainer
                center={[center.lat, center.lng]}
                zoom={13}
                style={{ height: '100%', width: '100%' }}
            >
                <TileLayer
                    attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
                    url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
                />

                {userLocation && (
                    <>
                        <Marker position={[userLocation.lat, userLocation.lng]} icon={userIcon}>
                            <Popup>
                                <div className="p-2 text-center">
                                    <h3 className="font-bold flex items-center justify-center gap-2">
                                        <User className="w-4 h-4" /> You are here
                                    </h3>
                                </div>
                            </Popup>
                        </Marker>
                        <RecenterMap lat={userLocation.lat} lng={userLocation.lng} />
                    </>
                )}

                {doctors.map((doctor) => (
                    (doctor.latitude && doctor.longitude) && (
                        <Marker
                            key={doctor.id}
                            position={[doctor.latitude, doctor.longitude]}
                            icon={doctorIcon}
                        >
                            <Popup>
                                <div className="p-1 min-w-[200px]">
                                    <h3 className="font-bold text-base mb-1">{doctor.name}</h3>
                                    <Badge variant="secondary" className="mb-2">{doctor.specialty}</Badge>

                                    <div className="space-y-2 text-sm text-gray-600 mb-3">
                                        <div className="flex items-center gap-1">
                                            <Star className="w-4 h-4 text-yellow-500 fill-yellow-500" />
                                            <span className="font-medium text-black">{doctor.rating.toFixed(1)}</span>
                                            <span>({doctor.total_reviews} reviews)</span>
                                        </div>
                                        {doctor.clinic_name && (
                                            <div className="flex items-start gap-1">
                                                <MapPin className="w-4 h-4 mt-0.5 flex-shrink-0" />
                                                <span>{doctor.clinic_name}</span>
                                            </div>
                                        )}
                                        {doctor.address && (
                                            <p className="text-xs ml-5">{doctor.address}</p>
                                        )}
                                    </div>

                                    <div className="flex gap-2">
                                        <Button
                                            size="sm"
                                            className="w-full"
                                            onClick={() => window.location.href = `/doctors/${doctor.id}`}
                                        >
                                            View Profile
                                        </Button>
                                        <Button
                                            size="sm"
                                            variant="outline"
                                            className="w-10 px-0"
                                            onClick={() => {
                                                window.open(
                                                    `https://www.google.com/maps/dir/?api=1&destination=${doctor.latitude},${doctor.longitude}`,
                                                    '_blank'
                                                );
                                            }}
                                            title="Get Directions"
                                        >
                                            <Navigation className="w-4 h-4" />
                                        </Button>
                                    </div>
                                </div>
                            </Popup>
                        </Marker>
                    )
                ))}
            </MapContainer>
        </div>
    );
}

export default function DoctorsMap(props: DoctorsMapProps) {
    return (
        <ErrorBoundary>
            <DoctorsMapContent {...props} />
        </ErrorBoundary>
    );
}
