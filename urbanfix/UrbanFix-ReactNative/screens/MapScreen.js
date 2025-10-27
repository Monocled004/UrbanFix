import React, { useEffect, useState } from 'react';
import { View, Text, StyleSheet, Dimensions, ActivityIndicator, Alert } from 'react-native';
import MapView, { Marker } from 'react-native-maps';

const DEFAULT_CENTER = {
  latitude: 15.235,
  longitude: 78.44,
  latitudeDelta: 10,
  longitudeDelta: 10,
};

export default function MapScreen() {
  const [reports, setReports] = useState([]);
  const [loading, setLoading] = useState(false);
  const [backendHost, setBackendHost] = useState(null);

  useEffect(() => {
    let cancelled = false;
    const candidates = [
      'http://192.168.101.10:5000', // your LAN IP (previously used)
      'http://10.0.2.2:5000', // Android emulator default host mapping
      'http://10.0.3.2:5000', // Genymotion mapping
      'http://127.0.0.1:5000', // local loopback (rarely reachable from device)
    ];

    const load = async () => {
      setLoading(true);
      let success = false;
      for (const base of candidates) {
        if (cancelled) break;
        try {
          const url = `${base}/api/locations`;
          const res = await fetch(url, { method: 'GET' });
          if (!res.ok) throw new Error(`Status ${res.status}`);
          const data = await res.json();
          const list = Array.isArray(data.locations) ? data.locations : (Array.isArray(data) ? data : []);
          const mapped = list.map(r => ({
            lat: Number(r.lat),
            lng: Number(r.lon),
            label: r.label || 'Report',
            volume: Number(r.votes) || 1,
            resolved: !!r.resolved,
          }));
          if (!cancelled) {
            setReports(mapped);
            setBackendHost(base);
          }
          success = true;
          break;
        } catch (err) {
          console.log('fetch failed for', base, err.message || err);
          // try next candidate
        }
      }

      if (!success && !cancelled) {
        Alert.alert('Network Error', 'Could not fetch locations from server. Showing sample data.');
        setReports([
          { lat: 28.6139, lng: 77.2090, label: 'Flood Report', volume: 5 },
          { lat: 28.6200, lng: 77.2200, label: 'Tsunami Report', volume: 2 },
          { lat: 28.6300, lng: 77.2000, label: 'Cyclone Report', volume: 8 },
        ]);
      }

      if (!cancelled) setLoading(false);
    };

    load();
    return () => { cancelled = true; };
  }, []);

  return (
    <View style={styles.container}>
      <Text style={styles.title}>🗺️ Map View</Text>
      {backendHost ? (
        <Text style={styles.subTitle}>Backend: {backendHost}</Text>
      ) : (
        <Text style={styles.subTitle}>Backend: (not connected)</Text>
      )}
      {loading ? (
        <ActivityIndicator size="large" color="#007bff" />
      ) : (
        <MapView style={styles.map} initialRegion={DEFAULT_CENTER}>
          {reports.map((r, idx) => (
            <Marker
              key={idx}
              coordinate={{ latitude: r.lat, longitude: r.lng }}
              title={r.label}
              description={`Volume: ${r.volume}`}
              pinColor={getColorByVolume(r.volume)}
            />
          ))}
        </MapView>
      )}
    </View>
  );
}

const getColorByVolume = (volume) => {
  if (volume >= 8) return 'red';
  if (volume >= 5) return 'orange';
  if (volume >= 2) return 'yellow';
  return 'green';
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    paddingTop: 40,
    backgroundColor: '#f9f9f9',
  },
  title: {
    fontSize: 22,
    fontWeight: 'bold',
    textAlign: 'center',
    marginBottom: 10,
  },
  map: {
    width: Dimensions.get('window').width,
    height: Dimensions.get('window').height - 100,
  },
});
